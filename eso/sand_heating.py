"""Heater and heat-exchanger models for sand thermal storage.

These are transparent screening calculations. They are not certified heater,
pressure-vessel, electrical-protection or equipment-selection tools.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil, exp, isfinite, pi, sqrt

from .air_properties import (
    air_properties_at_temperature,
    air_specific_enthalpy_j_kg,
    air_temperature_from_specific_enthalpy_k,
)
from .sand_battery import SandBedSimulation, SandBedSpec, simulate_sand_bed


def _node_energy_kwh(bed: SandBedSpec, temperature_c: float) -> float:
    """Sensible energy of one equal-mass node relative to ambient (kWh_th)."""
    mass = bed.sand_mass_kg / bed.node_count
    curve = bed.heat_capacity_curve
    if curve is not None:
        delta_h = curve.specific_enthalpy_kj_kg(temperature_c) - curve.specific_enthalpy_kj_kg(bed.ambient_temperature_c)
    else:
        delta_h = bed.specific_heat_kj_kg_k * (temperature_c - bed.ambient_temperature_c)
    return mass * delta_h / 3600.0

def _node_temperature_after_energy(bed: SandBedSpec, temperature_c: float, energy_kwh: float) -> float:
    """Invert node enthalpy after adding signed thermal energy (kWh_th)."""
    mass = bed.sand_mass_kg / bed.node_count
    curve = bed.heat_capacity_curve
    if curve is None:
        return temperature_c + energy_kwh * 3600.0 / (mass * bed.specific_heat_kj_kg_k)
    target_h = curve.specific_enthalpy_kj_kg(temperature_c) + energy_kwh * 3600.0 / mass
    return curve.temperature_from_specific_enthalpy_kj_kg(target_h)

def _node_wall_cooling(bed: SandBedSpec, temperature_c: float, ua_w_k: float, duration_s: float) -> tuple[float, float]:
    """Integrate wall cooling with local cp(T); report loss from enthalpy."""
    if ua_w_k <= 0 or duration_s <= 0 or temperature_c == bed.ambient_temperature_c:
        return temperature_c, 0.0
    mass = bed.sand_mass_kg / bed.node_count
    curve = bed.heat_capacity_curve
    initial_energy = _node_energy_kwh(bed, temperature_c)
    current = temperature_c
    sub_dt = duration_s / 32.0
    for _ in range(32):
        midpoint = 0.5 * (current + bed.ambient_temperature_c)
        cp = curve.specific_heat_kj_kg_k(midpoint) if curve is not None else bed.specific_heat_kj_kg_k
        current = bed.ambient_temperature_c + (current - bed.ambient_temperature_c) * exp(-ua_w_k * sub_dt / (mass * cp * 1000.0))
    loss = initial_energy - _node_energy_kwh(bed, current)
    return current, max(0.0, loss)

def _bed_energy_kwh(bed: SandBedSpec, temperatures: Sequence[float]) -> float:
    return sum(_node_energy_kwh(bed, value) for value in temperatures)


@dataclass(frozen=True)
class HeatingElementFamily:
    key: str
    label: str
    material: str
    geometry: str
    minimum_diameter_mm: float | None
    maximum_diameter_mm: float | None
    maximum_element_temperature_c: float | None
    surface_loading_min_w_cm2: float | None
    surface_loading_max_w_cm2: float | None
    source_url: str
    evidence_note: str
    rated_voltage_v: float | None = None
    phase_count: int | None = None
    rated_power_kw: float | None = None
    maximum_overall_length_mm: float | None = None


HEATING_ELEMENT_CATALOG = {
    "sic_globar_sg_sr": HeatingElementFamily(
        key="sic_globar_sg_sr",
        label="Kanthal Globar SG/SR silicon-carbide element",
        material="SiC",
        geometry="rod_or_tube",
        minimum_diameter_mm=12.0,
        maximum_diameter_mm=54.0,
        maximum_element_temperature_c=1625.0,
        surface_loading_min_w_cm2=3.0,
        surface_loading_max_w_cm2=8.0,
        source_url="https://www.kanthal.com/en/products/furnace-products/electric-heating-elements/silicon-carbide-heating-elements/element-grades/globar-sg-and-sr/",
        evidence_note=(
            "Manufacturer family data. Temperature and surface loading depend on "
            "grade, atmosphere, furnace design and operating cycle."
        ),
    ),
    "watlow_high_temperature_tubular": HeatingElementFamily(
        key="watlow_high_temperature_tubular",
        label="Watlow high-temperature tubular element (reference family)",
        material="Alloy 600 sheath / resistance element",
        geometry="tubular",
        minimum_diameter_mm=9.52,
        maximum_diameter_mm=10.9,
        maximum_element_temperature_c=983.0,
        maximum_overall_length_mm=6985.0,
        surface_loading_min_w_cm2=None,
        surface_loading_max_w_cm2=None,
        source_url="https://www.zesta.com/Products/Heaters/Tubular-Heaters/High-Temperature-Tubular-Heaters",
        evidence_note=(
            "Published reseller reproduction of Watlow data; verify the exact "
            "manufacturer datasheet and model before equipment selection."
        ),
    ),
}


def get_heating_element_family(key: str) -> HeatingElementFamily:
    try:
        return HEATING_ELEMENT_CATALOG[key]
    except KeyError as exc:
        raise ValueError(f"Unknown heating element family: {key}") from exc


@dataclass(frozen=True)
class ElementSizing:
    element_count: int
    active_surface_area_cm2_per_element: float
    total_active_surface_area_cm2: float
    minimum_power_kw_per_element: float
    maximum_power_kw_per_element: float
    selected_power_kw_per_element: float
    total_minimum_power_kw: float
    total_maximum_power_kw: float
    total_selected_power_kw: float


def size_cylindrical_element(
    diameter_mm: float,
    heated_length_m: float,
    surface_loading_w_cm2: float,
    family: HeatingElementFamily,
    *,
    element_count: int = 1,
) -> ElementSizing:
    """Estimate catalogue surface-loading power, not a sand-immersed element rating.

    Manufacturer furnace surface-loading ranges are context-specific. This
    arithmetic must not be interpreted as a validated rating for elements
    installed in or thermally coupled to a packed sand bed.
    """
    values = (diameter_mm, heated_length_m, surface_loading_w_cm2)
    if any(not isfinite(value) or value <= 0 for value in values):
        raise ValueError("Element dimensions and surface loading must be finite and > 0")
    if not isinstance(element_count, int) or element_count < 1:
        raise ValueError("element_count must be a positive integer")
    if family.surface_loading_min_w_cm2 is None or family.surface_loading_max_w_cm2 is None:
        raise ValueError("This family has no published surface-loading range")
    if family.minimum_diameter_mm and diameter_mm < family.minimum_diameter_mm:
        raise ValueError("Element diameter is below the catalogue family range")
    if family.maximum_diameter_mm and diameter_mm > family.maximum_diameter_mm:
        raise ValueError("Element diameter is above the catalogue family range")
    if not family.surface_loading_min_w_cm2 <= surface_loading_w_cm2 <= family.surface_loading_max_w_cm2:
        raise ValueError("Surface loading is outside the catalogue screening range")
    area_cm2 = pi * (diameter_mm / 10.0) * (heated_length_m * 100.0)
    minimum_per_element = area_cm2 * family.surface_loading_min_w_cm2 / 1000.0
    maximum_per_element = area_cm2 * family.surface_loading_max_w_cm2 / 1000.0
    selected_per_element = area_cm2 * surface_loading_w_cm2 / 1000.0
    return ElementSizing(
        element_count=element_count,
        active_surface_area_cm2_per_element=area_cm2,
        total_active_surface_area_cm2=area_cm2 * element_count,
        minimum_power_kw_per_element=minimum_per_element,
        maximum_power_kw_per_element=maximum_per_element,
        selected_power_kw_per_element=selected_per_element,
        total_minimum_power_kw=minimum_per_element * element_count,
        total_maximum_power_kw=maximum_per_element * element_count,
        total_selected_power_kw=selected_per_element * element_count,
    )


@dataclass(frozen=True)
class ElectricAirHeaterSpec:
    """Electric resistance air heater, normally installed outside the sand vessel."""

    rated_electrical_power_kw: float
    efficiency: float = 0.98
    maximum_outlet_air_temperature_c: float = 600.0
    pressure_drop_pa: float = 0.0
    duct_pressure_drop_pa: float = 0.0
    manifold_pressure_drop_pa: float = 0.0
    embedded_pipe_pressure_drop_pa: float = 0.0
    external_heat_exchanger_pressure_drop_pa: float = 0.0
    valves_and_fittings_pressure_drop_pa: float = 0.0
    fan_efficiency: float = 0.60
    supply_voltage_v: float | None = None
    phase_count: int | None = None

    @property
    def rated_current_a(self) -> float | None:
        if self.supply_voltage_v is None or self.phase_count is None:
            return None
        if self.phase_count == 1:
            return self.rated_electrical_power_kw * 1000.0 / self.supply_voltage_v
        return self.rated_electrical_power_kw * 1000.0 / (sqrt(3.0) * self.supply_voltage_v)

    @property
    def total_pressure_drop_pa(self) -> float:
        return sum((
            self.pressure_drop_pa,
            self.duct_pressure_drop_pa,
            self.manifold_pressure_drop_pa,
            self.embedded_pipe_pressure_drop_pa,
            self.external_heat_exchanger_pressure_drop_pa,
            self.valves_and_fittings_pressure_drop_pa,
        ))

    def validate(self) -> None:
        if not isfinite(self.rated_electrical_power_kw) or self.rated_electrical_power_kw <= 0:
            raise ValueError("rated_electrical_power_kw must be finite and > 0")
        if not 0 < self.efficiency <= 1:
            raise ValueError("efficiency must be in (0, 1]")
        if not isfinite(self.maximum_outlet_air_temperature_c):
            raise ValueError("maximum_outlet_air_temperature_c must be finite")
        for name in (
            "pressure_drop_pa",
            "duct_pressure_drop_pa",
            "manifold_pressure_drop_pa",
            "embedded_pipe_pressure_drop_pa",
            "external_heat_exchanger_pressure_drop_pa",
            "valves_and_fittings_pressure_drop_pa",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if not 0 < self.fan_efficiency <= 1:
            raise ValueError("fan_efficiency must be in (0, 1]")
        if self.supply_voltage_v is not None and (
            not isfinite(self.supply_voltage_v) or self.supply_voltage_v <= 0
        ):
            raise ValueError("supply_voltage_v must be finite and > 0")
        if self.phase_count is not None and self.phase_count not in (1, 3):
            raise ValueError("phase_count must be 1, 3 or None")
        if (self.supply_voltage_v is None) != (self.phase_count is None):
            raise ValueError("supply_voltage_v and phase_count must be set together")


@dataclass(frozen=True)
class ElectricAirHeaterStep:
    inlet_air_temperature_c: float
    outlet_air_temperature_c: float
    requested_electrical_power_kw: float
    actual_electrical_power_kw: float
    delivered_heat_kw_th: float
    unmet_heat_kw_th: float
    pressure_drop_pa: float
    fan_electric_power_kw: float
    status: str = "OK"


def heat_air_electrically(
    inlet_air_temperature_c: float,
    air_mass_flow_kg_s: float,
    requested_electrical_power_kw: float,
    spec: ElectricAirHeaterSpec,
    *,
    air_specific_heat_j_kg_k: float = 1005.0,
    air_density_kg_m3: float = 1.20,
    use_temperature_dependent_air_properties: bool = False,
    air_pressure_pa: float = 101325.0,
) -> ElectricAirHeaterStep:
    """Calculate air temperature rise from an electric resistance air heater."""
    spec.validate()
    for name, value in (
        ("inlet_air_temperature_c", inlet_air_temperature_c),
        ("air_mass_flow_kg_s", air_mass_flow_kg_s),
        ("requested_electrical_power_kw", requested_electrical_power_kw),
        ("air_specific_heat_j_kg_k", air_specific_heat_j_kg_k),
        ("air_density_kg_m3", air_density_kg_m3),
    ):
        if not isfinite(value):
            raise ValueError(f"{name} must be finite")
    if air_mass_flow_kg_s < 0 or requested_electrical_power_kw < 0:
        raise ValueError("Air mass flow must be >= 0 and requested power >= 0")
    if air_specific_heat_j_kg_k <= 0 or air_density_kg_m3 <= 0:
        raise ValueError("Air properties must be > 0")
    if air_mass_flow_kg_s == 0:
        # Fail-safe interlock: no airflow means no heater energization.
        return ElectricAirHeaterStep(
            inlet_air_temperature_c=inlet_air_temperature_c,
            outlet_air_temperature_c=inlet_air_temperature_c,
            requested_electrical_power_kw=requested_electrical_power_kw,
            actual_electrical_power_kw=0.0,
            delivered_heat_kw_th=0.0,
            unmet_heat_kw_th=requested_electrical_power_kw * spec.efficiency,
            pressure_drop_pa=0.0,
            fan_electric_power_kw=0.0,
            status="NO_FLOW_HEATER_INHIBITED",
        )

    requested_heat_kw = requested_electrical_power_kw * spec.efficiency
    available_heat_kw = (
        min(requested_electrical_power_kw, spec.rated_electrical_power_kw)
        * spec.efficiency
    )
    property_clamped = False
    if use_temperature_dependent_air_properties:
        if not isfinite(air_pressure_pa) or air_pressure_pa <= 0:
            raise ValueError("air_pressure_pa must be finite and > 0")
        inlet_temperature_k = inlet_air_temperature_c + 273.15
        maximum_outlet_temperature_k = (
            spec.maximum_outlet_air_temperature_c + 273.15
        )
        if maximum_outlet_temperature_k > 1200.0:
            raise ValueError(
                "Air property source ends at 1200 K; heater outlet limit is too high."
            )
        inlet_enthalpy = air_specific_enthalpy_j_kg(
            inlet_temperature_k,
            allow_low_temperature_extension=True,
        )
        maximum_outlet_enthalpy = air_specific_enthalpy_j_kg(
            maximum_outlet_temperature_k,
            allow_low_temperature_extension=True,
        )
        max_heat_kw = max(
            0.0,
            air_mass_flow_kg_s
            * (maximum_outlet_enthalpy - inlet_enthalpy)
            / 1000.0,
        )
        delivered = min(available_heat_kw, max_heat_kw)
        outlet_enthalpy = (
            inlet_enthalpy + delivered * 1000.0 / air_mass_flow_kg_s
        )
        outlet = (
            air_temperature_from_specific_enthalpy_k(
                outlet_enthalpy,
                allow_low_temperature_extension=True,
            ) - 273.15
        )
        mean_temperature_c = 0.5 * (inlet_air_temperature_c + outlet)
        mean_properties = air_properties_at_temperature(
            mean_temperature_c + 273.15,
            pressure_pa=air_pressure_pa,
            allow_temperature_clamp=True,
        )
        inlet_properties = air_properties_at_temperature(
            inlet_temperature_k,
            pressure_pa=air_pressure_pa,
            allow_temperature_clamp=True,
        )
        property_clamped = (
            mean_properties.source_temperature_clamped
            or inlet_properties.source_temperature_clamped
        )
        air_density_used = mean_properties.density_kg_m3
    else:
        max_heat_kw = (
            air_mass_flow_kg_s
            * air_specific_heat_j_kg_k
            * max(0.0, spec.maximum_outlet_air_temperature_c - inlet_air_temperature_c)
            / 1000.0
        )
        delivered = min(available_heat_kw, max_heat_kw)
        outlet = inlet_air_temperature_c + (
            delivered * 1000.0 / (air_mass_flow_kg_s * air_specific_heat_j_kg_k)
        )
        air_density_used = air_density_kg_m3
    volume_flow = air_mass_flow_kg_s / air_density_used
    fan_kw = spec.total_pressure_drop_pa * volume_flow / spec.fan_efficiency / 1000.0
    return ElectricAirHeaterStep(
        inlet_air_temperature_c=inlet_air_temperature_c,
        outlet_air_temperature_c=outlet,
        requested_electrical_power_kw=requested_electrical_power_kw,
        actual_electrical_power_kw=delivered / spec.efficiency,
        delivered_heat_kw_th=delivered,
        unmet_heat_kw_th=max(0.0, requested_heat_kw - delivered),
        pressure_drop_pa=spec.total_pressure_drop_pa,
        fan_electric_power_kw=fan_kw,
        status="AIR_PROPERTY_TABLE_CLAMPED" if property_clamped else "OK",
    )


@dataclass(frozen=True)
class HeatedAirSandSimulation:
    heater_steps: tuple[ElectricAirHeaterStep, ...]
    bed: SandBedSimulation
    total_heater_electricity_kwh: float
    total_auxiliary_fan_electricity_kwh: float
    total_fan_pressure_drop_pa: tuple[float, ...]
    air_mass_flow_kg_s: tuple[float, ...]


def simulate_electric_air_heated_sand_bed(
    inlet_air_temperature_c: Sequence[float],
    air_mass_flow_kg_s: Sequence[float],
    heater_power_kw: Sequence[float],
    bed: SandBedSpec,
    heater: ElectricAirHeaterSpec,
    *,
    timestep_hours: float = 1.0,
    flow_direction: Sequence[int] | None = None,
) -> HeatedAirSandSimulation:
    """Couple an external electric air heater to the existing packed-bed model."""
    lengths = {len(inlet_air_temperature_c), len(air_mass_flow_kg_s), len(heater_power_kw)}
    if len(lengths) != 1:
        raise ValueError("Air temperature, mass flow and heater power series must match")
    heater_steps = tuple(
        heat_air_electrically(
            t, m, p, heater,
            air_specific_heat_j_kg_k=bed.air_specific_heat_j_kg_k,
            air_density_kg_m3=bed.air_density_kg_m3,
            use_temperature_dependent_air_properties=(
                bed.use_temperature_dependent_air_properties
            ),
            air_pressure_pa=bed.air_pressure_pa,
        )
        for t, m, p in zip(inlet_air_temperature_c, air_mass_flow_kg_s, heater_power_kw)
    )
    bed_result = simulate_sand_bed(
        [step.outlet_air_temperature_c for step in heater_steps],
        air_mass_flow_kg_s,
        bed,
        timestep_hours=timestep_hours,
        flow_direction=flow_direction,
    )
    total_pressure = tuple(
        bed_step.fan_pressure_drop_pa + heater.total_pressure_drop_pa
        for bed_step in bed_result.steps
    )
    return HeatedAirSandSimulation(
        heater_steps=heater_steps,
        bed=bed_result,
        total_heater_electricity_kwh=sum(
            step.actual_electrical_power_kw * timestep_hours for step in heater_steps
        ),
        total_auxiliary_fan_electricity_kwh=sum(
            (
                pressure
                * (
                    flow
                    / (
                        air_properties_at_temperature(
                            (
                                0.5 * (
                                    float(inlet_air_temperature_c[index])
                                    + bed_result.steps[index].air_outlet_temperature_c
                                )
                                + 273.15
                            ),
                            pressure_pa=bed.air_pressure_pa,
                            allow_temperature_clamp=True,
                        ).density_kg_m3
                        if bed.use_temperature_dependent_air_properties
                        else bed.air_density_kg_m3
                    )
                )
                / heater.fan_efficiency
                / 1000.0
            ) * timestep_hours
            for index, (pressure, flow) in enumerate(
                zip(total_pressure, air_mass_flow_kg_s)
            )
        ),
        total_fan_pressure_drop_pa=total_pressure,
        air_mass_flow_kg_s=tuple(float(value) for value in air_mass_flow_kg_s),
    )


@dataclass(frozen=True)
class ProtectedDirectHeaterSpec:
    """Resistance elements in replaceable protected channels, not loose in sand."""

    rated_electrical_power_kw: float
    number_of_elements: int
    heat_transfer_area_per_element_m2: float
    overall_heat_transfer_w_m2_k: float
    maximum_sheath_temperature_c: float
    efficiency: float = 0.98

    def validate(self) -> None:
        if not isfinite(self.rated_electrical_power_kw) or self.rated_electrical_power_kw <= 0:
            raise ValueError("rated_electrical_power_kw must be finite and > 0")
        if not isinstance(self.number_of_elements, int) or self.number_of_elements < 1:
            raise ValueError("number_of_elements must be a positive integer")
        for name in ("heat_transfer_area_per_element_m2", "overall_heat_transfer_w_m2_k"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if not isfinite(self.maximum_sheath_temperature_c):
            raise ValueError("maximum_sheath_temperature_c must be finite")
        if not 0 < self.efficiency <= 1:
            raise ValueError("efficiency must be in (0, 1]")

    @property
    def total_heat_transfer_area_m2(self) -> float:
        return self.number_of_elements * self.heat_transfer_area_per_element_m2


@dataclass(frozen=True)
class ProtectedDirectHeaterStep:
    sand_temperatures_c: tuple[float, ...]
    requested_electrical_power_kw: float
    actual_electrical_power_kw: float
    delivered_heat_kw_th: float
    unmet_heat_kw_th: float
    stored_energy_kwh_th: float
    wall_loss_kwh_th: float
    energy_balance_residual_kwh: float
    status: str


@dataclass(frozen=True)
class ProtectedDirectHeaterSimulation:
    steps: tuple[ProtectedDirectHeaterStep, ...]
    final_sand_temperatures_c: tuple[float, ...]
    total_electrical_energy_kwh: float
    total_heat_to_sand_kwh_th: float
    total_wall_loss_kwh_th: float
    max_abs_energy_balance_residual_kwh: float


def simulate_protected_direct_heater_sand_bed(
    requested_electrical_power_kw: Sequence[float],
    bed: SandBedSpec,
    heater: ProtectedDirectHeaterSpec,
    *,
    timestep_hours: float = 1.0,
) -> ProtectedDirectHeaterSimulation:
    """Screen a protected direct-resistance heater exchanging heat with sand.

    Heater power is capped both by the electrical rating and by
    U*A*(maximum sheath temperature - mean sand temperature). Heat is spread
    uniformly over axial sand nodes. This is not a bare-element burial model.
    """
    bed.validate()
    heater.validate()
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")

    wall_ua_per_node = bed.wall_u_value_w_m2_k * bed.external_area_m2 / bed.node_count
    dt_seconds = timestep_hours * 3600.0
    ua_heater = (
        heater.overall_heat_transfer_w_m2_k * heater.total_heat_transfer_area_m2
    )
    sand = [bed.initial_temperature_c] * bed.node_count
    rows = []

    for index, requested_power in enumerate(requested_electrical_power_kw):
        if not isfinite(requested_power) or requested_power < 0:
            raise ValueError(f"requested_electrical_power_kw[{index}] must be finite and >= 0")
        before = _bed_energy_kwh(bed, sand)
        maximum_sand_temperature = max(sand)
        requested_heat_kw = requested_power * heater.efficiency
        available_heat_kw = (
            min(requested_power, heater.rated_electrical_power_kw) * heater.efficiency
        )
        cp_for_transfer = (
            bed.heat_capacity_curve.specific_heat_kj_kg_k(maximum_sand_temperature)
            if bed.heat_capacity_curve is not None
            else bed.specific_heat_kj_kg_k
        )
        total_bed_capacity_j_k = bed.sand_mass_kg * cp_for_transfer * 1000.0
        maximum_allowed_temperature_c = min(
            heater.maximum_sheath_temperature_c, bed.maximum_solid_temperature_c
        )
        sheath_temperature_headroom_k = max(
            0.0, maximum_allowed_temperature_c - maximum_sand_temperature
        )
        # Local-capacitance transfer screening bound. The enthalpy headroom
        # clamp below independently prevents any node exceeding its limit.
        transfer_bound_kwh = (
            total_bed_capacity_j_k
            * sheath_temperature_headroom_k
            * (1.0 - exp(-ua_heater * dt_seconds / total_bed_capacity_j_k))
            / 3_600_000.0
        )
        enthalpy_headroom_kwh = sum(
            _node_energy_kwh(bed, maximum_allowed_temperature_c)
            - _node_energy_kwh(bed, temperature)
            for temperature in sand
        )
        maximum_transfer_energy_kwh = min(
            transfer_bound_kwh, max(0.0, enthalpy_headroom_kwh)
        )
        transfer_limit_kw = maximum_transfer_energy_kwh / timestep_hours
        delivered_heat_kw = min(available_heat_kw, transfer_limit_kw)
        actual_power_kw = delivered_heat_kw / heater.efficiency
        heat_per_node_kwh = delivered_heat_kw * timestep_hours / bed.node_count
        wall_loss_kwh = 0.0
        updated = []
        for temperature in sand:
            after_heating = _node_temperature_after_energy(bed, temperature, heat_per_node_kwh)
            after_wall, node_wall_loss = _node_wall_cooling(bed, after_heating, wall_ua_per_node, dt_seconds)
            wall_loss_kwh += node_wall_loss
            updated.append(after_wall)
        sand = updated
        stored_after = _bed_energy_kwh(bed, sand)
        residual = (
            delivered_heat_kw * timestep_hours
            - wall_loss_kwh
            - (stored_after - before)
        )
        rows.append(ProtectedDirectHeaterStep(
            sand_temperatures_c=tuple(sand),
            requested_electrical_power_kw=requested_power,
            actual_electrical_power_kw=actual_power_kw,
            delivered_heat_kw_th=delivered_heat_kw,
            unmet_heat_kw_th=max(0.0, requested_heat_kw - delivered_heat_kw),
            stored_energy_kwh_th=stored_after,
            wall_loss_kwh_th=wall_loss_kwh,
            energy_balance_residual_kwh=residual,
            status=(
                "OVER_TEMPERATURE"
                if max(sand) > bed.maximum_solid_temperature_c
                else "OK"
            ),
        ))

    return ProtectedDirectHeaterSimulation(
        steps=tuple(rows),
        final_sand_temperatures_c=tuple(sand),
        total_electrical_energy_kwh=sum(
            row.actual_electrical_power_kw * timestep_hours for row in rows
        ),
        total_heat_to_sand_kwh_th=sum(
            row.delivered_heat_kw_th * timestep_hours for row in rows
        ),
        total_wall_loss_kwh_th=sum(row.wall_loss_kwh_th for row in rows),
        max_abs_energy_balance_residual_kwh=max(
            (abs(row.energy_balance_residual_kwh) for row in rows), default=0.0
        ),
    )


@dataclass(frozen=True)
class EmbeddedTubeSpec:
    """Indirect tube/coil exchanger embedded in a sand bed."""

    tube_outer_diameter_m: float
    tube_inner_diameter_m: float
    total_tube_length_m: float
    overall_heat_transfer_w_m2_k: float
    fluid_density_kg_m3: float
    fluid_specific_heat_j_kg_k: float
    fluid_dynamic_viscosity_pa_s: float
    minor_loss_coefficient: float = 0.0
    manifold_pressure_drop_pa: float = 0.0
    external_heat_exchanger_pressure_drop_pa: float = 0.0
    valves_and_fittings_pressure_drop_pa: float = 0.0
    pump_or_blower_efficiency: float = 0.60

    def validate(self) -> None:
        positive = (
            "tube_outer_diameter_m", "tube_inner_diameter_m", "total_tube_length_m",
            "overall_heat_transfer_w_m2_k", "fluid_density_kg_m3",
            "fluid_specific_heat_j_kg_k", "fluid_dynamic_viscosity_pa_s",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if self.tube_inner_diameter_m >= self.tube_outer_diameter_m:
            raise ValueError("Tube inner diameter must be smaller than outer diameter")
        if not isfinite(self.minor_loss_coefficient) or self.minor_loss_coefficient < 0:
            raise ValueError("minor_loss_coefficient must be finite and >= 0")
        for name in (
            "manifold_pressure_drop_pa",
            "external_heat_exchanger_pressure_drop_pa",
            "valves_and_fittings_pressure_drop_pa",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if not 0 < self.pump_or_blower_efficiency <= 1:
            raise ValueError("pump_or_blower_efficiency must be in (0, 1]")


@dataclass(frozen=True)
class TubeExchangeStep:
    fluid_outlet_temperature_c: float
    heat_to_sand_kwh_th: float
    pressure_drop_pa: float
    auxiliary_electric_power_kw: float
    sand_temperatures_c: tuple[float, ...]
    wall_loss_kwh_th: float
    energy_balance_residual_kwh: float
    status: str


@dataclass(frozen=True)
class TubeSandSimulation:
    steps: tuple[TubeExchangeStep, ...]
    final_sand_temperatures_c: tuple[float, ...]
    total_heat_to_sand_kwh_th: float
    total_auxiliary_electricity_kwh: float
    max_abs_energy_balance_residual_kwh: float


def _tube_pressure_drop_pa(
    mass_flow_kg_s: float, tube: EmbeddedTubeSpec
) -> tuple[float, float]:
    if mass_flow_kg_s == 0:
        return 0.0, 0.0
    area = pi * tube.tube_inner_diameter_m**2 / 4.0
    velocity = mass_flow_kg_s / (tube.fluid_density_kg_m3 * area)
    reynolds = (
        tube.fluid_density_kg_m3 * velocity * tube.tube_inner_diameter_m
        / tube.fluid_dynamic_viscosity_pa_s
    )
    friction = 64.0 / reynolds if reynolds < 2300 else 0.3164 / reynolds**0.25
    dynamic_pressure = 0.5 * tube.fluid_density_kg_m3 * velocity**2
    pressure = (
        (friction * tube.total_tube_length_m / tube.tube_inner_diameter_m
         + tube.minor_loss_coefficient) * dynamic_pressure
        + tube.manifold_pressure_drop_pa
        + tube.external_heat_exchanger_pressure_drop_pa
        + tube.valves_and_fittings_pressure_drop_pa
    )
    volume_flow = mass_flow_kg_s / tube.fluid_density_kg_m3
    power_kw = pressure * volume_flow / tube.pump_or_blower_efficiency / 1000.0
    return pressure, power_kw


def simulate_embedded_tube_sand_bed(
    inlet_fluid_temperature_c: Sequence[float],
    fluid_mass_flow_kg_s: Sequence[float],
    bed: SandBedSpec,
    tube: EmbeddedTubeSpec,
    *,
    timestep_hours: float = 1.0,
    flow_direction: Sequence[int] | None = None,
) -> TubeSandSimulation:
    """Simulate indirect tube-to-sand exchange with one fluid pass per step.

    Each axial solid node receives an equal tube length and area. The fluid is
    quasi-steady through the segments; sand nodes are transient. This is a
    screening approximation; tube-wall conduction and radial bed gradients are
    represented only through the supplied overall U value.
    """
    bed.validate()
    tube.validate()
    n = len(inlet_fluid_temperature_c)
    if len(fluid_mass_flow_kg_s) != n:
        raise ValueError("Fluid temperature and mass-flow series must have equal lengths")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if flow_direction is None:
        flow_direction = [1] * n
    if len(flow_direction) != n or any(d not in (-1, 1) for d in flow_direction):
        raise ValueError("flow_direction must contain one +1 or -1 value per step")

    tube_area_per_node = pi * tube.tube_outer_diameter_m * tube.total_tube_length_m / bed.node_count
    ua_per_node = tube.overall_heat_transfer_w_m2_k * tube_area_per_node
    dt_seconds = timestep_hours * 3600.0
    wall_ua_per_node = bed.wall_u_value_w_m2_k * bed.external_area_m2 / bed.node_count
    sand = [bed.initial_temperature_c] * bed.node_count
    rows = []

    for index, (inlet, flow, direction) in enumerate(zip(
        inlet_fluid_temperature_c, fluid_mass_flow_kg_s, flow_direction
    )):
        if not isfinite(inlet) or not isfinite(flow) or flow < 0:
            raise ValueError(f"Invalid tube-fluid input at step {index}")
        fluid_out = float(inlet)
        heat_from_fluid_kwh = 0.0
        wall_loss_kwh = 0.0
        before = _bed_energy_kwh(bed, sand)
        indices = range(bed.node_count) if direction == 1 else range(bed.node_count - 1, -1, -1)
        if flow > 0:
            capacity_rate = flow * tube.fluid_specific_heat_j_kg_k
            effectiveness = 1.0 - exp(-ua_per_node / capacity_rate)
            cp_for_stability = (
                bed.heat_capacity_curve.specific_heat_kj_kg_k(max(sand))
                if bed.heat_capacity_curve is not None
                else bed.specific_heat_kj_kg_k
            )
            node_capacity_j_k = bed.sand_mass_kg / bed.node_count * cp_for_stability * 1000.0
            exchange_fraction = (
                capacity_rate * effectiveness * dt_seconds / node_capacity_j_k
            )
            substep_count = max(1, ceil(exchange_fraction / 0.20))
            if substep_count > 10000:
                raise ValueError(
                    "Requested timestep/flow requires more than 10000 stability "
                    "substeps; reduce timestep_hours or revise the operating point."
                )
        else:
            capacity_rate = 0.0
            effectiveness = 0.0
            substep_count = 1

        substep_seconds = dt_seconds / substep_count
        heat_from_fluid_kwh = 0.0
        wall_loss_kwh = 0.0
        fluid_out = float(inlet)
        for _ in range(substep_count):
            updated = sand.copy()
            fluid_out_substep = float(inlet)
            for j in indices:
                if flow > 0:
                    heat_w = capacity_rate * (fluid_out_substep - sand[j]) * effectiveness
                    heat_kwh = heat_w * substep_seconds / 3_600_000.0
                    if heat_kwh > 0:
                        node_headroom_kwh = (
                            _node_energy_kwh(bed, bed.maximum_solid_temperature_c)
                            - _node_energy_kwh(bed, sand[j])
                        )
                        heat_kwh = min(heat_kwh, max(0.0, node_headroom_kwh))
                        heat_w = heat_kwh * 3_600_000.0 / substep_seconds
                    fluid_out_substep -= heat_w / capacity_rate
                else:
                    heat_kwh = 0.0
                after_exchange = _node_temperature_after_energy(bed, sand[j], heat_kwh)
                after_wall, node_wall_loss = _node_wall_cooling(bed, after_exchange, wall_ua_per_node, substep_seconds)
                wall_loss_kwh += node_wall_loss
                updated[j] = after_wall
            sand = updated
            if flow > 0:
                heat_from_fluid_kwh += (
                    capacity_rate * (float(inlet) - fluid_out_substep)
                    * substep_seconds / 3_600_000.0
                )
                fluid_out = fluid_out_substep

        # Interval-average outlet temperature consistent with integrated heat.
        if flow > 0:
            fluid_out = float(inlet) - (
                heat_from_fluid_kwh * 3_600_000.0
                / (flow * tube.fluid_specific_heat_j_kg_k * dt_seconds)
            )
        after = _bed_energy_kwh(bed, sand)
        residual = heat_from_fluid_kwh - wall_loss_kwh - (after - before)
        pressure, auxiliary = _tube_pressure_drop_pa(flow, tube)
        rows.append(TubeExchangeStep(
            fluid_outlet_temperature_c=fluid_out,
            heat_to_sand_kwh_th=heat_from_fluid_kwh,
            pressure_drop_pa=pressure,
            auxiliary_electric_power_kw=auxiliary,
            sand_temperatures_c=tuple(sand),
            wall_loss_kwh_th=wall_loss_kwh,
            energy_balance_residual_kwh=residual,
            status=(
                "OVER_TEMPERATURE"
                if max(sand) > bed.maximum_solid_temperature_c
                else "OK"
            ),
        ))

    return TubeSandSimulation(
        steps=tuple(rows),
        final_sand_temperatures_c=tuple(sand),
        total_heat_to_sand_kwh_th=sum(row.heat_to_sand_kwh_th for row in rows),
        total_auxiliary_electricity_kwh=sum(
            row.auxiliary_electric_power_kw * timestep_hours for row in rows
        ),
        max_abs_energy_balance_residual_kwh=max(
            (abs(row.energy_balance_residual_kwh) for row in rows), default=0.0
        ),
    )


@dataclass(frozen=True)
class SandHeatingArchitectureComparison:
    protected_direct: ProtectedDirectHeaterSimulation
    electric_hot_air: HeatedAirSandSimulation
    embedded_tube: TubeSandSimulation


def compare_sand_heating_architectures(
    requested_electrical_power_kw: Sequence[float],
    air_inlet_temperature_c: Sequence[float],
    air_mass_flow_kg_s: Sequence[float],
    tube_fluid_inlet_temperature_c: Sequence[float],
    tube_fluid_mass_flow_kg_s: Sequence[float],
    bed: SandBedSpec,
    direct_heater: ProtectedDirectHeaterSpec,
    air_heater: ElectricAirHeaterSpec,
    tube: EmbeddedTubeSpec,
    *,
    timestep_hours: float = 1.0,
) -> SandHeatingArchitectureComparison:
    """Run three independent heating arrangements from the same initial bed.

    The hot-air and tube circuits have separate fluid schedules because their
    mass flow, heat capacity and pressure characteristics need not be equal.
    Stored heat and temperature distributions can be compared when scenario
    boundaries are equivalent. Direct and hot-air cases report their electrical
    heater input. The embedded-tube case reports only pump/blower parasitics;
    its upstream thermal-source energy and any electricity used to create that
    heat are NOT modelled, so total electrical-input comparisons are invalid
    unless the caller adds that external source separately.
    """
    series_lengths = {
        len(requested_electrical_power_kw),
        len(air_inlet_temperature_c),
        len(air_mass_flow_kg_s),
        len(tube_fluid_inlet_temperature_c),
        len(tube_fluid_mass_flow_kg_s),
    }
    if len(series_lengths) != 1:
        raise ValueError("All comparison scenario series must have equal lengths")
    return SandHeatingArchitectureComparison(
        protected_direct=simulate_protected_direct_heater_sand_bed(
            requested_electrical_power_kw,
            bed,
            direct_heater,
            timestep_hours=timestep_hours,
        ),
        electric_hot_air=simulate_electric_air_heated_sand_bed(
            air_inlet_temperature_c,
            air_mass_flow_kg_s,
            requested_electrical_power_kw,
            bed,
            air_heater,
            timestep_hours=timestep_hours,
        ),
        embedded_tube=simulate_embedded_tube_sand_bed(
            tube_fluid_inlet_temperature_c,
            tube_fluid_mass_flow_kg_s,
            bed,
            tube,
            timestep_hours=timestep_hours,
        ),
    )
