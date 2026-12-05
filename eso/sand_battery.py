"""Transient 1D packed-bed sand thermal storage screening model.

Air is treated as quasi-steady plug flow through axial solid nodes during each
time step. Solid nodes store energy dynamically. This is a reduced Schumann-
style model, not a certified plant, vessel or safety design calculation.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import exp, isfinite, pi

from .enthalpy import (\n    quartz_enthalpy_j_kg,\n    quartz_specific_heat_j_kg_k,\n    quartz_temperature_from_enthalpy_c,\n)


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
    particle_density_kg_m3: float = 2650.0
    specific_heat_kj_kg_k: float = 0.84
    specific_heat_model: str = "constant"
    void_fraction: float = 0.40
    node_count: int = 20
    # None selects the Wakao-style packed-bed Nusselt correlation.
    air_solid_heat_transfer_w_m2_k: float | None = None
    air_thermal_conductivity_w_m_k: float = 0.026
    wall_u_value_w_m2_k: float = 0.20
    ambient_temperature_c: float = 20.0
    initial_temperature_c: float = 20.0
    maximum_solid_temperature_c: float = 500.0
    air_density_kg_m3: float = 1.20
    air_specific_heat_j_kg_k: float = 1005.0
    air_dynamic_viscosity_pa_s: float = 1.81e-5
    fan_efficiency: float = 0.60

    def validate(self) -> None:
        positive = (
            "sand_mass_kg",
            "bed_height_m",
            "particle_diameter_m",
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
        if self.specific_heat_model not in ("constant", "quartz_nist"):
            raise ValueError("specific_heat_model must be 'constant' or 'quartz_nist'")
        if not 0 < self.void_fraction < 1:
            raise ValueError("void_fraction must be in (0, 1)")
        if not isinstance(self.node_count, int) or not 1 <= self.node_count <= 500:
            raise ValueError("node_count must be an integer in [1, 500]")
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
        if not 0 < self.fan_efficiency <= 1:
            raise ValueError("fan_efficiency must be in (0, 1]")
        if self.initial_temperature_c > self.maximum_solid_temperature_c:
            raise ValueError("initial temperature exceeds configured maximum")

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
        if self.specific_heat_model == "quartz_nist":
            delta_h = quartz_enthalpy_j_kg(
                self.maximum_solid_temperature_c, self.ambient_temperature_c
            )
            return self.sand_mass_kg * delta_h / 3_600_000.0
        delta = self.maximum_solid_temperature_c - self.ambient_temperature_c
        return self.sand_mass_kg * self.specific_heat_kj_kg_k * delta / 3600.0

    def specific_heat_at_kj_kg_k(self, temperature_c: float) -> float:
        if self.specific_heat_model == "quartz_nist":
            return quartz_specific_heat_j_kg_k(temperature_c) / 1000.0
        return self.specific_heat_kj_kg_k

    @property
    def warnings(self) -> tuple[str, ...]:
        result = []
        if self.specific_heat_model == "quartz_nist":
            result.append(
                "quartz_nist uses measured NIST alpha-quartz reference data as a high-purity "
                "quartz proxy; it is not a batch-specific measurement of commercial sand."
            )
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


def particle_reynolds_number(mass_flow_kg_s: float, spec: SandBedSpec) -> float:
    """Return particle Reynolds number based on superficial bed velocity."""
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    superficial_velocity = mass_flow_kg_s / (
        spec.air_density_kg_m3 * spec.cross_section_area_m2
    )
    return (
        spec.air_density_kg_m3
        * superficial_velocity
        * spec.particle_diameter_m
        / spec.air_dynamic_viscosity_pa_s
    )


def air_solid_heat_transfer_coefficient_w_m2_k(
    mass_flow_kg_s: float,
    spec: SandBedSpec,
) -> float:
    """Estimate particle convection using Nu = 2 + 1.1 Re^0.6 Pr^(1/3).

    Uses superficial velocity and constant air properties. The correlation is
    an engineering estimate; it does not account for particle shape, radiation,
    channeling or temperature-dependent gas properties.
    """
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    if spec.air_solid_heat_transfer_w_m2_k is not None:
        return spec.air_solid_heat_transfer_w_m2_k
    if mass_flow_kg_s == 0:
        return 0.0
    reynolds = particle_reynolds_number(mass_flow_kg_s, spec)
    prandtl = (
        spec.air_specific_heat_j_kg_k
        * spec.air_dynamic_viscosity_pa_s
        / spec.air_thermal_conductivity_w_m_k
    )
    nusselt = 2.0 + 1.1 * reynolds**0.6 * prandtl ** (1.0 / 3.0)
    return nusselt * spec.air_thermal_conductivity_w_m_k / spec.particle_diameter_m


def ergun_pressure_drop_pa(mass_flow_kg_s: float, spec: SandBedSpec) -> float:
    """Estimate packed-bed pressure drop using the Ergun equation."""
    spec.validate()
    if not isfinite(mass_flow_kg_s) or mass_flow_kg_s < 0:
        raise ValueError("mass_flow_kg_s must be finite and >= 0")
    if mass_flow_kg_s == 0:
        return 0.0
    velocity = mass_flow_kg_s / (
        spec.air_density_kg_m3 * spec.cross_section_area_m2
    )
    epsilon = spec.void_fraction
    diameter = spec.particle_diameter_m
    viscous = (
        150.0 * spec.air_dynamic_viscosity_pa_s * (1.0 - epsilon) ** 2
        / (epsilon**3 * diameter**2) * velocity
    )
    inertial = (
        1.75 * spec.air_density_kg_m3 * (1.0 - epsilon)
        / (epsilon**3 * diameter) * velocity**2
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
    if flow_direction is None:
        flow_direction = [1] * n
    if len(flow_direction) != n or any(direction not in (-1, 1) for direction in flow_direction):
        raise ValueError("flow_direction must contain one +1 or -1 value per step")

    node_mass = spec.sand_mass_kg / spec.node_count
    node_capacity_kwh_per_k = (
        node_mass * spec.specific_heat_kj_kg_k / 3600.0
    )

    def node_energy_kwh(temperature_c: float) -> float:
        if spec.specific_heat_model == "quartz_nist":
            return node_mass * quartz_enthalpy_j_kg(
                temperature_c, spec.ambient_temperature_c
            ) / 3_600_000.0
        return (temperature_c - spec.ambient_temperature_c) * node_capacity_kwh_per_k

    def temperature_from_node_energy(energy_kwh: float) -> float:
        if spec.specific_heat_model == "quartz_nist":
            return quartz_temperature_from_enthalpy_c(
                energy_kwh * 3_600_000.0 / node_mass,
                spec.ambient_temperature_c,
                lower_temperature_c=-20.0,
                upper_temperature_c=1400.0,
            )
        return spec.ambient_temperature_c + energy_kwh / node_capacity_kwh_per_k

    def wall_cool_node(temperature_c: float, ambient_c: float, ua_w_k: float) -> tuple[float, float]:
        if ua_w_k == 0 or temperature_c == ambient_c:
            return temperature_c, 0.0
        if spec.specific_heat_model == "constant":
            exponent = ua_w_k * dt_seconds / (
                node_capacity_kwh_per_k * 3_600_000.0
            )
            final = ambient_c + (temperature_c - ambient_c) * exp(-exponent)
            return final, node_energy_kwh(temperature_c) - node_energy_kwh(final)
        # Implicit-Euler wall exchange, solved in temperature space. This is
        # unconditionally stable and closes the discrete energy balance.
        low, high = sorted((temperature_c, ambient_c))
        wall_factor = ua_w_k * dt_seconds / 3_600_000.0
        def residual(candidate_c: float) -> float:
            return (
                node_energy_kwh(candidate_c) - node_energy_kwh(temperature_c)
                + wall_factor * (candidate_c - ambient_c)
            )
        for _ in range(80):
            middle = (low + high) / 2.0
            value = residual(middle)
            if value > 0:
                high = middle
            else:
                low = middle
        final = (low + high) / 2.0
        return final, node_energy_kwh(temperature_c) - node_energy_kwh(final)
    solid_volume_per_node_m3 = node_mass / spec.particle_density_kg_m3
    particle_area_per_node_m2 = (
        6.0 * solid_volume_per_node_m3 / spec.particle_diameter_m
    )
    wall_area_per_node_m2 = spec.external_area_m2 / spec.node_count
    ua_wall_w_k = spec.wall_u_value_w_m2_k * wall_area_per_node_m2
    dt_seconds = timestep_hours * 3600.0
    solid = [spec.initial_temperature_c] * spec.node_count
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

        stored_before = sum(node_energy_kwh(temperature) for temperature in solid)
        air_temperature = inlet
        wall_loss_kwh = 0.0
        next_solid = solid.copy()
        if flow > 0:
            if spec.air_solid_heat_transfer_w_m2_k is None:
                reynolds = particle_reynolds_number(flow, spec)
                if reynolds < 15 or reynolds > 8500:
                    simulation_warnings.append(
                        "The Wakao-style heat-transfer correlation is being used outside "
                        "its commonly reported particle-Reynolds range (about 15–8500); "
                        "treat h as uncertain and verify against data."
                    )
            air_capacity_rate_w_k = flow * spec.air_specific_heat_j_kg_k
            h = air_solid_heat_transfer_coefficient_w_m2_k(flow, spec)
            ua_air_w_k = h * particle_area_per_node_m2
            effectiveness = 1.0 - exp(-ua_air_w_k / air_capacity_rate_w_k)
            node_indices = range(spec.node_count) if direction == 1 else range(
                spec.node_count - 1, -1, -1
            )
        else:
            air_capacity_rate_w_k = 0.0
            effectiveness = 0.0
            node_indices = range(spec.node_count)

        for node_index in node_indices:
            temperature = solid[node_index]
            if flow > 0:
                heat_w = (
                    air_capacity_rate_w_k
                    * (air_temperature - temperature)
                    * effectiveness
                )
                air_temperature -= heat_w / air_capacity_rate_w_k
                heat_kwh = heat_w * dt_seconds / 3_600_000.0
            else:
                heat_kwh = 0.0
            temperature_after_air = temperature_from_node_energy(
                node_energy_kwh(temperature) + heat_kwh
            )

            # Constant-cp mode retains the original exact exponential solution;
            # variable-cp mode uses an implicit enthalpy balance for wall exchange.
            temperature_after_wall, wall_kwh = wall_cool_node(
                temperature_after_air, ambient, ua_wall_w_k
            )
            next_solid[node_index] = temperature_after_wall
            wall_loss_kwh += wall_kwh

        solid = next_solid
        stored_after = sum(node_energy_kwh(temperature) for temperature in solid)
        storage_change = stored_after - stored_before
        air_heat_from_inlet_kwh = (
            flow * spec.air_specific_heat_j_kg_k
            * (inlet - air_temperature) * dt_seconds / 3_600_000.0
        )
        residual = air_heat_from_inlet_kwh - wall_loss_kwh - storage_change
        pressure_drop = ergun_pressure_drop_pa(flow, spec)
        volumetric_flow_m3_s = flow / spec.air_density_kg_m3
        fan_power_kw = (
            pressure_drop * volumetric_flow_m3_s / spec.fan_efficiency / 1000.0
        )
        status = (
            "OVER_TEMPERATURE"
            if max(solid) > spec.maximum_solid_temperature_c
            else "OK"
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
    )
