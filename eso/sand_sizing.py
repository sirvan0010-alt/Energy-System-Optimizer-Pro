"""Preliminary sizing of a packed-bed sand thermal store.

This module converts a useful thermal-capacity and discharge-power target into
screening dimensions and air-flow estimates. It is not a certified equipment,
vessel, electrical or safety design tool.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, pi

from .sand_battery import SandBedSpec, ergun_pressure_drop_pa, get_sand_material


@dataclass(frozen=True)
class SandBatteryDesignRequest:
    """User targets and explicit assumptions for a first-pass design."""

    usable_capacity_kwh_th: float
    usable_temperature_swing_k: float
    bed_height_m: float
    discharge_power_kw_th: float
    charge_power_kw_th: float | None = None
    air_temperature_drop_k: float = 150.0
    charge_air_temperature_drop_k: float = 150.0
    material_key: str = "coarse_silica_0_8_2"
    void_fraction: float = 0.40
    particle_sphericity: float = 1.0
    utilization_factor: float = 0.85
    node_count: int = 20
    ambient_temperature_c: float = 20.0
    allow_quartz_transition_override: bool = False
    wall_u_value_w_m2_k: float = 0.20
    fan_efficiency: float = 0.60
    heater_efficiency: float = 0.98
    maximum_pressure_drop_pa: float | None = 5000.0

    def validate(self) -> None:
        positive = (
            "usable_capacity_kwh_th",
            "usable_temperature_swing_k",
            "bed_height_m",
            "discharge_power_kw_th",
            "air_temperature_drop_k",
            "charge_air_temperature_drop_k",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if self.charge_power_kw_th is not None and (
            not isfinite(self.charge_power_kw_th) or self.charge_power_kw_th <= 0
        ):
            raise ValueError("charge_power_kw_th must be finite and > 0 or None")
        if not isfinite(self.void_fraction) or not 0 < self.void_fraction < 1:
            raise ValueError("void_fraction must be finite and in (0, 1)")
        if not isfinite(self.particle_sphericity) or not 0 < self.particle_sphericity <= 1:
            raise ValueError("particle_sphericity must be finite and in (0, 1]")
        for name in ("utilization_factor", "fan_efficiency", "heater_efficiency"):
            value = getattr(self, name)
            if not isfinite(value) or not 0 < value <= 1:
                raise ValueError(f"{name} must be finite and in (0, 1]")
        if not isinstance(self.node_count, int) or not 1 <= self.node_count <= 500:
            raise ValueError("node_count must be an integer in [1, 500]")
        if not isfinite(self.ambient_temperature_c):
            raise ValueError("ambient_temperature_c must be finite")
        if not isfinite(self.wall_u_value_w_m2_k) or self.wall_u_value_w_m2_k < 0:
            raise ValueError("wall_u_value_w_m2_k must be finite and >= 0")
        if self.maximum_pressure_drop_pa is not None and (
            not isfinite(self.maximum_pressure_drop_pa) or self.maximum_pressure_drop_pa <= 0
        ):
            raise ValueError("maximum_pressure_drop_pa must be finite and > 0 or None")


@dataclass(frozen=True)
class SandBatteryDesign:
    """Calculated first-pass dimensions and operating-point estimates."""

    sand_mass_kg: float
    ideal_capacity_kwh_th: float
    user_derated_capacity_kwh_th: float
    packed_volume_m3: float
    cross_section_area_m2: float
    vessel_internal_diameter_m: float
    bed_height_m: float
    target_discharge_power_kw_th: float
    target_charge_power_kw_th: float
    charge_power_assumed_equal_to_discharge: bool
    required_air_mass_flow_kg_s: float
    required_charge_air_mass_flow_kg_s: float
    required_charge_air_volume_flow_m3_h: float
    estimated_charge_bed_pressure_drop_pa: float
    charge_bed_only_fan_electric_power_kw: float
    required_air_volume_flow_m3_h: float
    estimated_bed_pressure_drop_pa: float
    estimated_discharge_bed_only_fan_electric_power_kw: float
    estimated_heater_electrical_input_kw: float
    screening_spec: SandBedSpec
    warnings: tuple[str, ...]
    status: str
    discharge_bed_only_fan_electric_power_kw: float
    user_supplied_utilization_factor: float
    capacity_basis: str

    @property
    def estimated_usable_capacity_kwh_th(self) -> float:
        """Deprecated compatibility alias; this is not transiently deliverable heat."""
        return self.user_derated_capacity_kwh_th

    @property
    def bed_only_fan_electric_power_kw(self) -> float:
        """Legacy alias for discharge-side packed-bed-only fan power."""
        return self.discharge_bed_only_fan_electric_power_kw

    @property
    def estimated_ideal_fan_electric_power_kw(self) -> float:
        """Legacy alias; this is electrical input, not ideal fluid power."""
        return self.estimated_discharge_bed_only_fan_electric_power_kw


def design_sand_battery(request: SandBatteryDesignRequest) -> SandBatteryDesign:
    """Size sand mass, cylindrical bed and air flow from explicit user targets.

    Capacity is sensible heat over the requested solid-temperature swing.
    utilization_factor is an explicit design derating assumption, not a
    prediction from the transient solver. Air flow is based on the requested
    thermal discharge power and an assumed air temperature drop.
    """
    request.validate()
    material = get_sand_material(request.material_key)

    # kWh = kg * kJ/(kg K) * K / 3600. Utilization is applied explicitly.
    sand_mass = (
        request.usable_capacity_kwh_th * 3600.0
        / (
            material.specific_heat_kj_kg_k
            * request.usable_temperature_swing_k
            * request.utilization_factor
        )
    )
    bulk_density = material.particle_density_kg_m3 * (1.0 - request.void_fraction)
    packed_volume = sand_mass / bulk_density
    cross_section = packed_volume / request.bed_height_m
    vessel_diameter = (4.0 * cross_section / pi) ** 0.5

    provisional_spec = SandBedSpec(
        sand_mass_kg=sand_mass,
        bed_height_m=request.bed_height_m,
        particle_diameter_m=material.particle_diameter_m,
        particle_sphericity=request.particle_sphericity,
        particle_density_kg_m3=material.particle_density_kg_m3,
        specific_heat_kj_kg_k=material.specific_heat_kj_kg_k,
        void_fraction=request.void_fraction,
        node_count=request.node_count,
        wall_u_value_w_m2_k=request.wall_u_value_w_m2_k,
        ambient_temperature_c=request.ambient_temperature_c,
        initial_temperature_c=request.ambient_temperature_c,
        maximum_solid_temperature_c=(
            request.ambient_temperature_c + request.usable_temperature_swing_k
        ),
        allow_quartz_transition_override=request.allow_quartz_transition_override,
        fan_efficiency=request.fan_efficiency,
        maximum_pressure_drop_pa=request.maximum_pressure_drop_pa,
    )
    provisional_spec.validate()

    # Qdot = mdot * cp_air * deltaT. Air properties come from the bed spec.
    air_mass_flow = (
        request.discharge_power_kw_th * 1000.0
        / (
            provisional_spec.air_specific_heat_j_kg_k
            * request.air_temperature_drop_k
        )
    )
    air_volume_flow_m3_s = air_mass_flow / provisional_spec.air_density_kg_m3
    pressure_drop = ergun_pressure_drop_pa(air_mass_flow, provisional_spec)
    fan_power_kw = (
        pressure_drop * air_volume_flow_m3_s / request.fan_efficiency / 1000.0
    )

    charge_power = (
        request.discharge_power_kw_th
        if request.charge_power_kw_th is None
        else request.charge_power_kw_th
    )
    charge_air_mass_flow = (
        charge_power * 1000.0
        / (
            provisional_spec.air_specific_heat_j_kg_k
            * request.charge_air_temperature_drop_k
        )
    )
    charge_air_volume_flow_m3_s = (
        charge_air_mass_flow / provisional_spec.air_density_kg_m3
    )
    charge_pressure_drop = ergun_pressure_drop_pa(
        charge_air_mass_flow, provisional_spec
    )
    charge_fan_power_kw = (
        charge_pressure_drop * charge_air_volume_flow_m3_s
        / request.fan_efficiency / 1000.0
    )
    heater_input_kw = charge_power / request.heater_efficiency

    warnings = list(provisional_spec.warnings)
    if request.charge_power_kw_th is None:
        warnings.append(
            "No separate charging power was supplied; charging power is assumed "
            "equal to discharge power for this screening estimate."
        )
    if (
        request.maximum_pressure_drop_pa is not None
        and max(pressure_drop, charge_pressure_drop) > request.maximum_pressure_drop_pa
    ):
        warnings.append(
            "Estimated packed-bed pressure drop exceeds the user-specified limit; "
            "change grain size, bed geometry or air-flow architecture."
        )
    if max(pressure_drop, charge_pressure_drop) > 5000:
        warnings.append(
            "High packed-bed pressure drop on at least one operating direction: "
            "compare indirect heat exchange or a different bed geometry before "
            "selecting a blower."
        )
    warnings.append(
        "Capacity uses a user-supplied utilization factor; it is a derated sensible-heat "
        "estimate, not heat proven deliverable above a minimum outlet-temperature threshold."
    )
    warnings.append(
        "Fan estimate is PACKED-BED-ONLY: ducts, filters, manifolds, heater, bends "
        "and fittings are excluded and must be added separately."
    )
    status = (
        "PRESSURE_DROP_EXCESSIVE"
        if request.maximum_pressure_drop_pa is not None
        and max(pressure_drop, charge_pressure_drop)
        > request.maximum_pressure_drop_pa
        else "SCREENING_ONLY"
    )
    warnings.append(
        "Heater electrical input is a simple efficiency estimate; it does not "
        "size elements, wiring, protection, controls or a certified heater."
    )

    return SandBatteryDesign(
        sand_mass_kg=sand_mass,
        ideal_capacity_kwh_th=provisional_spec.ideal_sensible_capacity_kwh_th,
        user_derated_capacity_kwh_th=(
            provisional_spec.ideal_sensible_capacity_kwh_th * request.utilization_factor
        ),
        packed_volume_m3=packed_volume,
        cross_section_area_m2=cross_section,
        vessel_internal_diameter_m=vessel_diameter,
        bed_height_m=request.bed_height_m,
        target_discharge_power_kw_th=request.discharge_power_kw_th,
        target_charge_power_kw_th=charge_power,
        charge_power_assumed_equal_to_discharge=request.charge_power_kw_th is None,
        required_air_mass_flow_kg_s=air_mass_flow,
        required_charge_air_mass_flow_kg_s=charge_air_mass_flow,
        required_charge_air_volume_flow_m3_h=charge_air_volume_flow_m3_s * 3600.0,
        estimated_charge_bed_pressure_drop_pa=charge_pressure_drop,
        charge_bed_only_fan_electric_power_kw=charge_fan_power_kw,
        required_air_volume_flow_m3_h=air_volume_flow_m3_s * 3600.0,
        estimated_bed_pressure_drop_pa=pressure_drop,
        estimated_discharge_bed_only_fan_electric_power_kw=fan_power_kw,
        estimated_heater_electrical_input_kw=heater_input_kw,
        screening_spec=provisional_spec,
        warnings=tuple(warnings),
        status=status,
        discharge_bed_only_fan_electric_power_kw=fan_power_kw,
        user_supplied_utilization_factor=request.utilization_factor,
        capacity_basis="USER_DERATED_SENSIBLE_HEAT_NOT_TRANSIENTLY_DELIVERABLE",
    )
