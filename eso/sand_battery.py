"""Transient 1D packed-bed sand thermal storage screening model.

Air is treated as quasi-steady plug flow through axial solid nodes during each
time step. Solid nodes store energy dynamically. This is a reduced Schumann-
style model, not a certified plant, vessel or safety design calculation.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil, exp, isfinite, pi

from .air_properties import (
    AirProperties,
    air_properties_at_temperature,
    air_specific_enthalpy_j_kg,
    air_temperature_from_specific_enthalpy_k,
)
from .packed_bed_transport import (
    calculate_axial_transport_conductivity,
    calculate_wakao_kagei_axial_transport,
)
from .sand_properties import SandHeatCapacityCurve


@dataclass(frozen=True)
class SandMaterialPreset:
    """Illustrative material data; replace with supplier/test data for design."""

    key: str
    label: str
    particle_diameter_m: float
    particle_density_kg_m3: float
    specific_heat_kj_kg_k: float
    note: str


SAND_MATERIAL_PRESETS = {
    "pool_filter_0_4_0_8": SandMaterialPreset(
        "pool_filter_0_4_0_8",
        "Pool filter quartz sand 0.4–0.8 mm",
        0.0006,
        2650.0,
        0.84,
        "Median grain size and heat capacity are screening assumptions, not a batch certificate.",
    ),
    "coarse_silica_0_8_2": SandMaterialPreset(
        "coarse_silica_0_8_2",
        "Coarse silica sand 0.8–2.0 mm",
        0.0014,
        2650.0,
        0.84,
        "Representative diameter; actual grading and thermal properties vary by supplier.",
    ),
    "silica_grit_2_5": SandMaterialPreset(
        "silica_grit_2_5",
        "Silica grit 2–5 mm",
        0.0035,
        2650.0,
        0.84,
        "Representative diameter; actual grading and thermal properties vary by supplier.",
    ),
}


def get_sand_material(key: str) -> SandMaterialPreset:
    """Return a named screening preset."""
    try:
        return SAND_MATERIAL_PRESETS[key]
    except KeyError as exc:
        raise ValueError(f"Unknown sand material preset: {key}") from exc


@dataclass(frozen=True)
class SandBedSpec:
    """Cylindrical packed bed with uniform material and axial solid nodes."""

    sand_mass_kg: float
    bed_height_m: float
    particle_diameter_m: float = 0.0014
    particle_sphericity: float = 1.0
    particle_density_kg_m3: float = 2650.0
    specific_heat_kj_kg_k: float = 0.84
    heat_capacity_curve: SandHeatCapacityCurve | None = None
    void_fraction: float = 0.40
    node_count: int = 20
    # None selects the Wakao-style packed-bed Nusselt correlation.
    air_solid_heat_transfer_w_m2_k: float | None = None
    air_thermal_conductivity_w_m_k: float = 0.026
    wall_u_value_w_m2_k: float = 0.20
    ambient_temperature_c: float = 20.0
    initial_temperature_c: float = 20.0
    maximum_solid_temperature_c: float = 500.0
    allow_quartz_transition_override: bool = False
    air_density_kg_m3: float = 1.20
    air_specific_heat_j_kg_k: float = 1005.0
    air_dynamic_viscosity_pa_s: float = 1.81e-5
    fan_efficiency: float = 0.60
    maximum_pressure_drop_pa: float | None = 5000.0
    use_temperature_dependent_air_properties: bool = False
    air_pressure_pa: float = 101325.0
    axial_effective_conductivity_w_m_k: float = 0.0
    axial_transport_model: str = "constant"
    solid_axial_conductivity_w_m_k: float = 0.0
    rosseland_extinction_coefficient_m_inv: float | None = None
    optically_thick_radiation: bool = False
    wall_loss_area_m2: float | None = None

    def validate(self) -> None:
        positive = (
            "sand_mass_kg",
            "bed_height_m",
            "particle_diameter_m",
            "particle_sphericity",
            "particle_density_kg_m3",
            "specific_heat_kj_kg_k",
            "air_thermal_conductivity_w_m_k",
            "air_density_kg_m3",
            "air_specific_heat_j_kg_k",
            "air_dynamic_viscosity_pa_s",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if self.air_solid_heat_transfer_w_m2_k is not None:
            value = self.air_solid_heat_transfer_w_m2_k
            if not isfinite(value) or value <= 0:
                raise ValueError("air_solid_heat_transfer_w_m2_k must be > 0 or None")
        if not 0 < self.void_fraction < 1:
            raise ValueError("void_fraction must be in (0, 1)")
        if self.particle_sphericity > 1:
            raise ValueError("particle_sphericity must be in (0, 1]")
        if not isinstance(self.node_count, int):
            raise TypeError("node_count must be an integer")
        if not 1 <= self.node_count <= 2000:
            raise ValueError("node_count must be in [1, 2000]")
        if not isfinite(self.wall_u_value_w_m2_k) or self.wall_u_value_w_m2_k < 0:
            raise ValueError("wall_u_value_w_m2_k must be finite and >= 0")
        for name in (
            "ambient_temperature_c",
            "initial_temperature_c",
            "maximum_solid_temperature_c",
        ):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if self.maximum_solid_temperature_c <= self.ambient_temperature_c:
            raise ValueError("maximum_solid_temperature_c must exceed ambient")
        if (
            self.maximum_solid_temperature_c >= 550.0
            and not self.allow_quartz_transition_override
        ):
            raise ValueError(
                "Silica/quartz maximum temperature reaches the alpha-beta transition "
                "risk zone (>=550 °C). Set allow_quartz_transition_override=True only "
                "for an explicitly reviewed research scenario; this is not a safety approval."
            )
        if not 0 < self.fan_efficiency <= 1:
            raise ValueError("fan_efficiency must be in (0, 1]")
        if not isinstance(self.use_temperature_dependent_air_properties, bool):
            raise TypeError("use_temperature_dependent_air_properties must be bool")
        if not isfinite(self.air_pressure_pa) or self.air_pressure_pa <= 0:
            raise ValueError("air_pressure_pa must be finite and > 0")
        if (
            not isfinite(self.axial_effective_conductivity_w_m_k)
            or self.axial_effective_conductivity_w_m_k < 0
        ):
            raise ValueError("axial_effective_conductivity_w_m_k must be finite and >= 0")
        if self.axial_transport_model not in {
            "constant", "wakao_kagei", "piecewise_fluid_phase"
        }:
            raise ValueError(
                "axial_transport_model must be constant, wakao_kagei or piecewise_fluid_phase"
            )
        if (
            not isfinite(self.solid_axial_conductivity_w_m_k)
            or self.solid_axial_conductivity_w_m_k < 0
        ):
            raise ValueError("solid_axial_conductivity_w_m_k must be finite and >= 0")
        if self.axial_transport_model != "constant" and (
            self.axial_effective_conductivity_w_m_k != 0
        ):
            raise ValueError(
                "Set axial_effective_conductivity_w_m_k=0 when using a dynamic axial model"
            )
        if self.rosseland_extinction_coefficient_m_inv is not None and (
            not isfinite(self.rosseland_extinction_coefficient_m_inv)
            or self.rosseland_extinction_coefficient_m_inv <= 0
        ):
            raise ValueError("Rosseland extinction coefficient must be finite and > 0")
        if self.optically_thick_radiation != (
            self.rosseland_extinction_coefficient_m_inv is not None
        ):
            raise ValueError(
                "Optically thick radiation requires both its explicit flag and "
                "a Rosseland extinction coefficient"
            )
        if self.optically_thick_radiation and self.axial_transport_model == "constant":
            raise ValueError("Rosseland radiation requires a dynamic axial transport model")
        if self.wall_loss_area_m2 is not None and (
            not isfinite(self.wall_loss_area_m2) or self.wall_loss_area_m2 <= 0
        ):
            raise ValueError("wall_loss_area_m2 must be finite and > 0 or None")
        if self.maximum_pressure_drop_pa is not None and (
            not isfinite(self.maximum_pressure_drop_pa)
            or self.maximum_pressure_drop_pa <= 0
        ):
            raise ValueError("maximum_pressure_drop_pa must be finite and > 0 or None")
        if self.initial_temperature_c > self.maximum_solid_temperature_c:
            raise ValueError("initial temperature exceeds configured maximum")
        if self.heat_capacity_curve is not None:
            curve = self.heat_capacity_curve
            if not curve.minimum_temperature_c <= self.ambient_temperature_c:
                raise ValueError("cp(T) curve must cover the ambient reference temperature")
            if not curve.minimum_temperature_c <= self.initial_temperature_c <= curve.maximum_temperature_c:
                raise ValueError("cp(T) curve must cover the initial solid temperature")
            if self.maximum_solid_temperature_c > curve.maximum_temperature_c:
                raise ValueError("cp(T) curve must cover maximum_solid_temperature_c")

    @property
    def bulk_density_kg_m3(self) -> float:
        return self.particle_density_kg_m3 * (1.0 - self.void_fraction)

    @property
    def packed_volume_m3(self) -> float:
        return self.sand_mass_kg / self.bulk_density_kg_m3

    @property
    def cross_section_area_m2(self) -> float:
        return self.packed_volume_m3 / self.bed_height_m

    @property
    def diameter_m(self) -> float:
        return (4.0 * self.cross_section_area_m2 / pi) ** 0.5

    @property
    def external_area_m2(self) -> float:
        radius = self.diameter_m / 2.0
        return 2.0 * pi * radius * self.bed_height_m + 2.0 * pi * radius**2

    @property
    def ideal_sensible_capacity_kwh_th(self) -> float:
        """Ideal sensible capacity from ambient to maximum solid temperature.

        When a bounded cp(T) dataset is configured, integrate its specific
        enthalpy rather than multiplying by the legacy constant-cp value.
        This is an ideal material capacity; it excludes gradients, losses,
        residual energy and heat-exchanger limitations.
        """
        if self.heat_capacity_curve is not None:
            curve = self.heat_capacity_curve
            delta_h_kj_kg = (
                curve.specific_enthalpy_kj_kg(self.maximum_solid_temperature_c)
                - curve.specific_enthalpy_kj_kg(self.ambient_temperature_c)
            )
            return self.sand_mass_kg * delta_h_kj_kg / 3600.0
        delta = self.maximum_solid_temperature_c - self.ambient_temperature_c
        return self.sand_mass_kg * self.specific_heat_kj_kg_k * delta / 3600.0

    @property
    def warnings(self) -> tuple[str, ...]:
        result = []
        if self.maximum_solid_temperature_c >= 550.0:
            result.append(
                "Quartz undergoes an alpha-beta transition near 573 °C; "
                "thermal cycling, grading and mechanical degradation need material testing."
            )
        if self.maximum_solid_temperature_c > 800.0:
            result.append(
                "High-temperature vessel, seals, insulation, oxidation and safety design "
                "are outside this model."
            )
        return tuple(result)


@dataclass(frozen=True)
class SandBedStep:
    solid_temperatures_c: tuple[float, ...]
    air_outlet_temperature_c: float
    air_heat_to_solid_kwh_th: float
    wall_loss_kwh_th: float
    stored_energy_kwh_th: float
    storage_change_kwh_th: float
    fan_pressure_drop_pa: float
    fan_electric_power_kw: float
    energy_balance_residual_kwh: float
    status: str


@dataclass(frozen=True)
class SandBedSimulation:
    steps: tuple[SandBedStep, ...]
    final_solid_temperatures_c: tuple[float, ...]
    total_air_heat_to_solid_kwh_th: float
    total_wall_loss_kwh_th: float
    total_fan_electricity_kwh: float
    max_abs_energy_balance_residual_kwh: float
    warnings: tuple[str, ...]
    # False means the numeric air/solid heat total is only a partial sum:
    # at least one interval was deliberately left unevaluated.
    air_solid_exchange_complete: bool
    out_of_model_range_step_indices: tuple[int, ...]


def _air_properties_for_spec(
    spec: SandBedSpec, temperature_c: float | None = None
) -> AirProperties | None:
    """Return sourced variable air properties when that mode is enabled."""
    if not spec.use_temperature_dependent_air_properties:
        return None
    evaluation_c = spec.ambient_temperature_c if temperature_c is None else temperature_c
    temperature_k = evaluation_c + 273.15
    if temperature_k > 1200.0:
        raise ValueError("Air property source ends at 1200 K; extrapolation is not allowed.")
    return air_properties_at_temperature(
        temperature_k, pressure_pa=spec.air_pressure_pa, allow_temperature_clamp=True
    )


def particle_reynolds_number(
    mass_flow_kg_s: float, spec: SandBedSpec, *, air_temperature_c: float | None = None
) -> float:
    """Return particle Reynolds number based on superficial bed velocity."""
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    properties = _air_properties_for_spec(spec, air_temperature_c)
    density = properties.density_kg_m3 if properties else spec.air_density_kg_m3
    viscosity = properties.dynamic_viscosity_pa_s if properties else spec.air_dynamic_viscosity_pa_s
    superficial_velocity = mass_flow_kg_s / (density * spec.cross_section_area_m2)
    return density * superficial_velocity * spec.particle_diameter_m / viscosity


def air_solid_heat_transfer_coefficient_w_m2_k(
    mass_flow_kg_s: float,
    spec: SandBedSpec,
    *,
    air_temperature_c: float | None = None,
) -> float:
    """Estimate particle convection using Nu = 2 + 1.1 Re^0.6 Pr^(1/3).

    Uses superficial velocity. If enabled on SandBedSpec, gas properties are
    evaluated at the supplied mean film temperature; otherwise legacy
    constant properties are retained. The correlation remains an engineering
    estimate and does not account for particle shape, radiation or channeling.
    """
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    if spec.air_solid_heat_transfer_w_m2_k is not None:
        return spec.air_solid_heat_transfer_w_m2_k
    if mass_flow_kg_s == 0:
        return 0.0
    properties = _air_properties_for_spec(spec, air_temperature_c)
    reynolds = particle_reynolds_number(
        mass_flow_kg_s, spec, air_temperature_c=air_temperature_c
    )
    if reynolds < 15 or reynolds > 8500:
        raise ValueError(
            f"Wakao-style correlation is outside its stated particle-Re range "
            f"(Re_p={reynolds:.3g}; accepted screening interval 15–8500). "
            "Supply an independently justified air_solid_heat_transfer_w_m2_k "
            "or change the operating point."
        )
    cp = properties.specific_heat_j_kg_k if properties else spec.air_specific_heat_j_kg_k
    viscosity = properties.dynamic_viscosity_pa_s if properties else spec.air_dynamic_viscosity_pa_s
    conductivity = properties.thermal_conductivity_w_m_k if properties else spec.air_thermal_conductivity_w_m_k
    prandtl = cp * viscosity / conductivity
    nusselt = 2.0 + 1.1 * reynolds**0.6 * prandtl ** (1.0 / 3.0)
    return nusselt * conductivity / spec.particle_diameter_m


def ergun_pressure_drop_pa(
    mass_flow_kg_s: float, spec: SandBedSpec, *, air_temperature_c: float | None = None
) -> float:
    """Estimate packed-bed pressure drop using the Ergun equation."""
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    if mass_flow_kg_s == 0:
        return 0.0
    properties = _air_properties_for_spec(spec, air_temperature_c)
    density = properties.density_kg_m3 if properties else spec.air_density_kg_m3
    viscosity = properties.dynamic_viscosity_pa_s if properties else spec.air_dynamic_viscosity_pa_s
    velocity = mass_flow_kg_s / (density * spec.cross_section_area_m2)
    epsilon = spec.void_fraction
    diameter = spec.particle_diameter_m
    viscous = (
        150.0 * viscosity * (1.0 - epsilon) ** 2
        / (
            epsilon**3 * diameter**2 * spec.particle_sphericity**2
        ) * velocity
    )
    inertial = (
        1.75 * density * (1.0 - epsilon)
        / (epsilon**3 * diameter * spec.particle_sphericity) * velocity**2
    )
    return (viscous + inertial) * spec.bed_height_m


def simulate_sand_bed(
    inlet_air_temperature_c: Sequence[float],
    air_mass_flow_kg_s: Sequence[float],
    spec: SandBedSpec,
    *,
    timestep_hours: float = 1.0,
    ambient_temperature_c: Sequence[float] | None = None,
    flow_direction: Sequence[int] | None = None,
    initial_solid_temperatures_c: Sequence[float] | None = None,
) -> SandBedSimulation:
    """Simulate charging/discharging through a packed bed.

    Positive heat transfer charges the sand. Negative transfer means the sand
    heats the air. Direction +1 enters axial node 0; -1 enters the last node.
    Air is quasi-steady within a step; solid temperatures evolve dynamically.
    """
    spec.validate()
    n = len(inlet_air_temperature_c)
    if len(air_mass_flow_kg_s) != n:
        raise ValueError("temperature and mass-flow series must have equal lengths")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if ambient_temperature_c is None:
        ambient_temperature_c = [spec.ambient_temperature_c] * n
    if len(ambient_temperature_c) != n:
        raise ValueError("ambient_temperature_c must match the input series")
    if spec.heat_capacity_curve is not None:
        curve = spec.heat_capacity_curve
        for index, value in enumerate(ambient_temperature_c):
            if not curve.minimum_temperature_c <= float(value) <= curve.maximum_temperature_c:
                raise ValueError(
                    f"ambient_temperature_c[{index}] is outside the cp(T) dataset range"
                )
        # The cp(T) dataset describes the solid storage material only.
        # Air inlet temperatures may legitimately lie outside that dataset;
        # only solid-node temperatures are converted through h_sand(T).
    if flow_direction is None:
        flow_direction = [1] * n
    if len(flow_direction) != n or any(direction not in (-1, 1) for direction in flow_direction):
        raise ValueError("flow_direction must contain one +1 or -1 value per step")

    node_mass = spec.sand_mass_kg / spec.node_count

    def node_enthalpy_kj_kg(temperature_c: float) -> float:
        if spec.heat_capacity_curve is not None:
            return spec.heat_capacity_curve.specific_enthalpy_kj_kg(temperature_c)
        return spec.specific_heat_kj_kg_k * temperature_c

    def node_cp_kj_kg_k(temperature_c: float) -> float:
        if spec.heat_capacity_curve is not None:
            return spec.heat_capacity_curve.specific_heat_kj_kg_k(temperature_c)
        return spec.specific_heat_kj_kg_k

    def node_temperature_from_enthalpy(enthalpy_kj_kg: float) -> float:
        if spec.heat_capacity_curve is not None:
            return spec.heat_capacity_curve.temperature_from_specific_enthalpy_kj_kg(enthalpy_kj_kg)
        return enthalpy_kj_kg / spec.specific_heat_kj_kg_k

    ambient_enthalpy_kj_kg = node_enthalpy_kj_kg(spec.ambient_temperature_c)

    def node_stored_energy_kwh(temperature_c: float) -> float:
        return node_mass * (node_enthalpy_kj_kg(temperature_c) - ambient_enthalpy_kj_kg) / 3600.0

    solid_volume_per_node_m3 = node_mass / spec.particle_density_kg_m3
    particle_area_per_node_m2 = (
        6.0 * solid_volume_per_node_m3
        / (spec.particle_diameter_m * spec.particle_sphericity)
    )
    wall_loss_area = (spec.external_area_m2 if spec.wall_loss_area_m2 is None else spec.wall_loss_area_m2)
    wall_area_per_node_m2 = wall_loss_area / spec.node_count
    ua_wall_w_k = spec.wall_u_value_w_m2_k * wall_area_per_node_m2
    dt_seconds = timestep_hours * 3600.0
    if initial_solid_temperatures_c is None:
        solid = [spec.initial_temperature_c] * spec.node_count
    else:
        if len(initial_solid_temperatures_c) != spec.node_count:
            raise ValueError("initial_solid_temperatures_c must match node_count")
        solid = [float(value) for value in initial_solid_temperatures_c]
        if any(
            not isfinite(value)
            or value > spec.maximum_solid_temperature_c
            for value in solid
        ):
            raise ValueError("Initial solid profile contains invalid or over-limit temperatures")
        if spec.heat_capacity_curve is not None and any(
            not spec.heat_capacity_curve.minimum_temperature_c
            <= value
            <= spec.heat_capacity_curve.maximum_temperature_c
            for value in solid
        ):
            raise ValueError("Initial solid profile is outside the cp(T) dataset range")
    rows: list[SandBedStep] = []
    simulation_warnings = list(spec.warnings)

    for index, (inlet, flow, ambient, direction) in enumerate(zip(
        inlet_air_temperature_c, air_mass_flow_kg_s, ambient_temperature_c, flow_direction
    )):
        inlet = float(inlet)
        flow = float(flow)
        ambient = float(ambient)
        if not isfinite(inlet) or not isfinite(ambient):
            raise ValueError(f"Air and ambient temperatures must be finite at step {index}")
        if not isfinite(flow) or flow < 0:
            raise ValueError(f"air_mass_flow_kg_s[{index}] must be finite and >= 0")

        stored_before = sum(node_stored_energy_kwh(temperature) for temperature in solid)
        air_temperature = inlet
        wall_loss_kwh = 0.0
        next_solid = solid.copy()
        exchange_flow = flow
        out_of_model_range = False
        mean_solid_temperature_c = sum(solid) / len(solid)
        film_temperature_c = 0.5 * (inlet + mean_solid_temperature_c)
        air_properties = _air_properties_for_spec(spec, film_temperature_c)
        air_cp_j_kg_k = air_properties.specific_heat_j_kg_k if air_properties else spec.air_specific_heat_j_kg_k
        reynolds = particle_reynolds_number(
            flow, spec, air_temperature_c=film_temperature_c
        ) if flow > 0 else 0.0
        if air_properties and air_properties.source_temperature_clamped:
            warning = "AIR_PROPERTY_TABLE_CLAMPED: below 300 K, 300 K properties were used."
            if warning not in simulation_warnings:
                simulation_warnings.append(warning)
        axial_effective_conductivity_w_m_k = spec.axial_effective_conductivity_w_m_k
        if spec.axial_transport_model != "constant":
            gas_conductivity = (
                air_properties.thermal_conductivity_w_m_k
                if air_properties else spec.air_thermal_conductivity_w_m_k
            )
            gas_viscosity = (
                air_properties.dynamic_viscosity_pa_s
                if air_properties else spec.air_dynamic_viscosity_pa_s
            )
            prandtl = air_cp_j_kg_k * gas_viscosity / gas_conductivity
            transport_kwargs = {
                "mean_temperature_k": film_temperature_c + 273.15,
                "particle_reynolds_number": reynolds,
                "prandtl_number": prandtl,
                "gas_thermal_conductivity_w_m_k": gas_conductivity,
                "void_fraction": spec.void_fraction,
                "solid_axial_conductivity_w_m_k": (
                    spec.solid_axial_conductivity_w_m_k
                ),
                "rosseland_extinction_coefficient_m_inv": (
                    spec.rosseland_extinction_coefficient_m_inv
                ),
                "optically_thick_assumption_confirmed": (
                    spec.optically_thick_radiation
                ),
            }
            if spec.axial_transport_model == "wakao_kagei":
                transport = calculate_wakao_kagei_axial_transport(
                    gas_thermal_conductivity_w_m_k=gas_conductivity,
                    particle_reynolds_number=reynolds,
                    prandtl_number=prandtl,
                    solid_axial_conductivity_w_m_k=(
                        spec.solid_axial_conductivity_w_m_k
                    ),
                    mean_temperature_k=film_temperature_c + 273.15,
                    rosseland_extinction_coefficient_m_inv=(
                        spec.rosseland_extinction_coefficient_m_inv
                    ),
                    optically_thick_assumption_confirmed=(
                        spec.optically_thick_radiation
                    ),
                )
            else:
                transport = calculate_axial_transport_conductivity(
                    **transport_kwargs
                )
            axial_effective_conductivity_w_m_k = (
                transport.total_axial_w_m_k
            )
        if (
            flow > 0
            and spec.air_solid_heat_transfer_w_m2_k is None
            and not 15.0 <= reynolds <= 8500.0
        ):
            # Do not silently extrapolate the Wakao-style correlation. Keep
            # the chronology alive, but explicitly mark this interval as
            # unevaluated: no air/solid heat exchange is applied.
            exchange_flow = 0.0
            out_of_model_range = True
            simulation_warnings.append(
                "OUT_OF_MODEL_RANGE: step "
                f"{index} has particle Reynolds number Re_p={reynolds:.3g}, "
                "outside the automatic correlation interval 15–8500; "
                "air/solid heat exchange was not simulated for this interval."
            )
        if exchange_flow > 0:
            air_capacity_rate_w_k = exchange_flow * air_cp_j_kg_k
            h = air_solid_heat_transfer_coefficient_w_m2_k(
                exchange_flow, spec, air_temperature_c=film_temperature_c
            )
            ua_air_w_k = h * particle_area_per_node_m2
            effectiveness = 1.0 - exp(-ua_air_w_k / air_capacity_rate_w_k)
            node_indices = range(spec.node_count) if direction == 1 else range(
                spec.node_count - 1, -1, -1
            )
            minimum_node_cp = min(node_cp_kj_kg_k(t) for t in solid)
            node_capacity_j_k = node_mass * minimum_node_cp * 1000.0
            exchange_fraction = (
                air_capacity_rate_w_k * effectiveness * dt_seconds
                / node_capacity_j_k
            )
            # Explicit solid-node updates are substepped so a node can never
            # receive more than 20% of its thermal capacity-rate coupling in
            # one substep. This prevents non-physical overshoot at coarse dt.
            substep_count = max(1, ceil(exchange_fraction / 0.20))
            if substep_count > 10000:
                raise ValueError(
                    "Requested timestep/flow requires more than 10000 stability "
                    "substeps; reduce timestep_hours or revise the operating point."
                )
        else:
            air_capacity_rate_w_k = 0.0
            effectiveness = 0.0
            node_indices = range(spec.node_count)
            substep_count = 1

        # Explicit axial diffusion needs its own stability limit, independent
        # of the air/solid exchange substepping above.
        if axial_effective_conductivity_w_m_k > 0 and spec.node_count > 1:
            axial_conductance_w_k = (
                axial_effective_conductivity_w_m_k
                * spec.cross_section_area_m2
                / (spec.bed_height_m / spec.node_count)
            )
            minimum_solid_cp_kj_kg_k = min(
                node_cp_kj_kg_k(value) for value in solid
            )
            node_capacity_j_k = (
                node_mass * minimum_solid_cp_kj_kg_k * 1000.0
            )
            axial_stability_fraction = (
                2.0 * axial_conductance_w_k * dt_seconds
                / node_capacity_j_k
            )
            substep_count = max(
                substep_count, ceil(axial_stability_fraction / 0.4)
            )
        if substep_count > 10000:
            raise ValueError(
                "Requested timestep/transport requires more than 10000 "
                "stability substeps; reduce timestep_hours or transport coefficients."
            )

        substep_seconds = dt_seconds / substep_count
        air_heat_from_inlet_kwh = 0.0
        wall_loss_kwh = 0.0
        air_temperature = inlet
        for _ in range(substep_count):
            next_solid = solid.copy()
            air_temperature_substep = inlet
            for node_index in node_indices:
                temperature = solid[node_index]
                if exchange_flow > 0:
                    heat_w = (
                        air_capacity_rate_w_k
                        * (air_temperature_substep - temperature)
                        * effectiveness
                    )
                    if spec.use_temperature_dependent_air_properties:
                        current_air_enthalpy = air_specific_enthalpy_j_kg(
                            air_temperature_substep + 273.15,
                            allow_low_temperature_extension=True,
                        )
                        target_air_enthalpy = (
                            current_air_enthalpy - heat_w / exchange_flow
                        )
                        air_temperature_substep = (
                            air_temperature_from_specific_enthalpy_k(
                                target_air_enthalpy,
                                allow_low_temperature_extension=True,
                            ) - 273.15
                        )
                    else:
                        air_temperature_substep -= (
                            heat_w / air_capacity_rate_w_k
                        )
                    heat_kwh = heat_w * substep_seconds / 3_600_000.0
                else:
                    heat_kwh = 0.0
                # Axial solid-phase conduction/dispersion is evaluated from
                # the previous substep profile with zero-flux end boundaries.
                # It is conservative: internal node fluxes cancel pairwise.
                axial_heat_kwh = 0.0
                axial_k = axial_effective_conductivity_w_m_k
                if axial_k > 0 and spec.node_count > 1:
                    conductance_w_k = (
                        axial_k * spec.cross_section_area_m2
                        / (spec.bed_height_m / spec.node_count)
                    )
                    axial_power_w = 0.0
                    if node_index > 0:
                        axial_power_w += conductance_w_k * (
                            solid[node_index - 1] - temperature
                        )
                    if node_index < spec.node_count - 1:
                        axial_power_w += conductance_w_k * (
                            solid[node_index + 1] - temperature
                        )
                    axial_heat_kwh = (
                        axial_power_w * substep_seconds / 3_600_000.0
                    )
                enthalpy_after_air = (
                    node_enthalpy_kj_kg(temperature)
                    + (heat_kwh + axial_heat_kwh) * 3600.0 / node_mass
                )
                temperature_after_air = node_temperature_from_enthalpy(enthalpy_after_air)
                cp_at_midpoint = node_cp_kj_kg_k(
                    0.5 * (temperature_after_air + ambient)
                )
                wall_exponent = (
                    ua_wall_w_k * substep_seconds
                    / (node_mass * cp_at_midpoint * 1000.0)
                )
                temperature_after_wall = ambient + (
                    temperature_after_air - ambient
                ) * exp(-wall_exponent)
                wall_kwh = (
                    node_mass
                    * (node_enthalpy_kj_kg(temperature_after_air)
                       - node_enthalpy_kj_kg(temperature_after_wall))
                    / 3600.0
                )
                next_solid[node_index] = temperature_after_wall
                wall_loss_kwh += wall_kwh
            solid = next_solid
            if exchange_flow > 0:
                if spec.use_temperature_dependent_air_properties:
                    inlet_enthalpy = air_specific_enthalpy_j_kg(
                        inlet + 273.15,
                        allow_low_temperature_extension=True,
                    )
                    outlet_enthalpy = air_specific_enthalpy_j_kg(
                        air_temperature_substep + 273.15,
                        allow_low_temperature_extension=True,
                    )
                    air_heat_from_inlet_kwh += (
                        exchange_flow * (inlet_enthalpy - outlet_enthalpy)
                        * substep_seconds / 3_600_000.0
                    )
                else:
                    air_heat_from_inlet_kwh += (
                        exchange_flow * air_cp_j_kg_k
                        * (inlet - air_temperature_substep)
                        * substep_seconds / 3_600_000.0
                    )
                air_temperature = air_temperature_substep

        # Report the interval-average outlet temperature, not merely the
        # final internal substep's outlet temperature.
        if exchange_flow > 0:
            if spec.use_temperature_dependent_air_properties:
                mean_outlet_enthalpy = (
                    air_specific_enthalpy_j_kg(
                        inlet + 273.15,
                        allow_low_temperature_extension=True,
                    )
                    - air_heat_from_inlet_kwh * 3_600_000.0
                    / (exchange_flow * dt_seconds)
                )
                air_temperature = (
                    air_temperature_from_specific_enthalpy_k(
                        mean_outlet_enthalpy,
                        allow_low_temperature_extension=True,
                    ) - 273.15
                )
            else:
                air_temperature = inlet - (
                    air_heat_from_inlet_kwh * 3_600_000.0
                    / (exchange_flow * air_cp_j_kg_k * dt_seconds)
                )
        stored_after = sum(node_stored_energy_kwh(temperature) for temperature in solid)
        storage_change = stored_after - stored_before
        residual = air_heat_from_inlet_kwh - wall_loss_kwh - storage_change
        mean_air_temperature_c = 0.5 * (inlet + air_temperature)
        pressure_properties = _air_properties_for_spec(spec, mean_air_temperature_c)
        pressure_drop = ergun_pressure_drop_pa(
            flow, spec, air_temperature_c=mean_air_temperature_c
        )
        if (
            spec.maximum_pressure_drop_pa is not None
            and pressure_drop > spec.maximum_pressure_drop_pa
        ):
            simulation_warnings.append(
                "PRESSURE_DROP_EXCESSIVE: estimated packed-bed pressure drop "
                f"{pressure_drop:.0f} Pa exceeds configured limit "
                f"{spec.maximum_pressure_drop_pa:.0f} Pa."
            )
        fan_density = pressure_properties.density_kg_m3 if pressure_properties else spec.air_density_kg_m3
        volumetric_flow_m3_s = flow / fan_density
        fan_power_kw = (
            pressure_drop * volumetric_flow_m3_s / spec.fan_efficiency / 1000.0
        )
        status = (
            "OVER_TEMPERATURE"
            if max(solid) > spec.maximum_solid_temperature_c
            else (
                "OUT_OF_MODEL_RANGE"
                if out_of_model_range
                else (
                    "PRESSURE_DROP_EXCESSIVE"
                    if spec.maximum_pressure_drop_pa is not None
                    and pressure_drop > spec.maximum_pressure_drop_pa
                    else "OK"
                )
            )
        )
        rows.append(SandBedStep(
            solid_temperatures_c=tuple(solid),
            air_outlet_temperature_c=air_temperature,
            air_heat_to_solid_kwh_th=air_heat_from_inlet_kwh,
            wall_loss_kwh_th=wall_loss_kwh,
            stored_energy_kwh_th=stored_after,
            storage_change_kwh_th=storage_change,
            fan_pressure_drop_pa=pressure_drop,
            fan_electric_power_kw=fan_power_kw,
            energy_balance_residual_kwh=residual,
            status=status,
        ))

    return SandBedSimulation(
        steps=tuple(rows),
        final_solid_temperatures_c=tuple(solid),
        total_air_heat_to_solid_kwh_th=sum(
            row.air_heat_to_solid_kwh_th for row in rows
        ),
        total_wall_loss_kwh_th=sum(row.wall_loss_kwh_th for row in rows),
        total_fan_electricity_kwh=sum(
            row.fan_electric_power_kw * timestep_hours for row in rows
        ),
        max_abs_energy_balance_residual_kwh=max(
            (abs(row.energy_balance_residual_kwh) for row in rows),
            default=0.0,
        ),
        warnings=tuple(dict.fromkeys(simulation_warnings)),
        air_solid_exchange_complete=all(
            row.status != "OUT_OF_MODEL_RANGE" for row in rows
        ),
        out_of_model_range_step_indices=tuple(
            index for index, row in enumerate(rows)
            if row.status == "OUT_OF_MODEL_RANGE"
        ),
    )
