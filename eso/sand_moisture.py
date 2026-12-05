"""Transient moisture heating, evaporation and vent-capacity screening model.

The model is an open/vented control volume. It accounts for sensible heating of
dry sand and liquid water, latent vaporisation, steam superheat and the
specified maximum vapor discharge. It does NOT calculate vessel pressure,
two-phase flow, condensation, local boiling, or certify a vent design.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

WATER_CP_KJ_KG_K = 4.18
STEAM_CP_KJ_KG_K = 2.01
WATER_LATENT_HEAT_KJ_KG = 2257.0
WATER_BOILING_TEMPERATURE_C = 100.0


@dataclass(frozen=True)
class SandMoistureSpec:
    dry_sand_mass_kg: float
    initial_moisture_kg_per_kg_dry: float
    initial_temperature_c: float
    dry_sand_cp_kj_kg_k: float
    maximum_vent_mass_flow_kg_s: float
    steam_outlet_temperature_c: float = 100.0
    maximum_sand_temperature_c: float = 500.0

    def validate(self) -> None:
        positive = (
            "dry_sand_mass_kg",
            "dry_sand_cp_kj_kg_k",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in (
            "initial_moisture_kg_per_kg_dry",
            "maximum_vent_mass_flow_kg_s",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if not isfinite(self.initial_temperature_c) or self.initial_temperature_c > 100:
            raise ValueError("initial_temperature_c must be finite and <= 100 °C")
        if (
            not isfinite(self.steam_outlet_temperature_c)
            or self.steam_outlet_temperature_c < 100
        ):
            raise ValueError("steam_outlet_temperature_c must be finite and >= 100 °C")
        if (
            not isfinite(self.maximum_sand_temperature_c)
            or self.maximum_sand_temperature_c <= 100
        ):
            raise ValueError("maximum_sand_temperature_c must be finite and > 100 °C")
        if self.initial_temperature_c > self.maximum_sand_temperature_c:
            raise ValueError("initial temperature exceeds maximum_sand_temperature_c")


@dataclass(frozen=True)
class SandMoistureState:
    sand_temperature_c: float
    liquid_water_kg: float
    cumulative_vapor_kg: float


@dataclass(frozen=True)
class SandMoistureStep:
    state: SandMoistureState
    heat_input_kwh_th: float
    sensible_storage_change_kwh_th: float
    vapor_enthalpy_out_kwh_th: float
    vapor_generated_kg: float
    vapor_rate_kg_s: float
    unused_heat_kwh_th: float
    energy_balance_residual_kwh: float
    status: str


def initial_moisture_state(spec: SandMoistureSpec) -> SandMoistureState:
    spec.validate()
    return SandMoistureState(
        sand_temperature_c=spec.initial_temperature_c,
        liquid_water_kg=(
            spec.dry_sand_mass_kg * spec.initial_moisture_kg_per_kg_dry
        ),
        cumulative_vapor_kg=0.0,
    )


def simulate_moisture_step(
    spec: SandMoistureSpec,
    state: SandMoistureState,
    heat_input_kwh_th: float,
    timestep_hours: float,
) -> SandMoistureStep:
    """Apply one heat-input interval; excess heat is explicitly left unused."""
    spec.validate()
    if not isfinite(heat_input_kwh_th) or heat_input_kwh_th < 0:
        raise ValueError("heat_input_kwh_th must be finite and >= 0")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if (
        not isfinite(state.sand_temperature_c)
        or state.sand_temperature_c < spec.initial_temperature_c
        or state.sand_temperature_c > spec.maximum_sand_temperature_c
        or (
            state.liquid_water_kg > 1e-12
            and state.sand_temperature_c > 100.0
        )
        or not isfinite(state.liquid_water_kg)
        or state.liquid_water_kg < 0
        or not isfinite(state.cumulative_vapor_kg)
        or state.cumulative_vapor_kg < 0
    ):
        raise ValueError("Invalid moisture state")

    heat_kj = heat_input_kwh_th * 3600.0
    remaining_kj = heat_kj
    temperature = state.sand_temperature_c
    water = state.liquid_water_kg
    sensible_change_kj = 0.0
    vapor_out_kj = 0.0
    vapor_kg = 0.0

    # Heat the coupled dry solid + remaining liquid water to the boiling point.
    if temperature < WATER_BOILING_TEMPERATURE_C:
        delta_t = WATER_BOILING_TEMPERATURE_C - temperature
        capacity_kj_k = (
            spec.dry_sand_mass_kg * spec.dry_sand_cp_kj_kg_k
            + water * WATER_CP_KJ_KG_K
        )
        required_kj = capacity_kj_k * delta_t
        used_kj = min(remaining_kj, required_kj)
        temperature += used_kj / capacity_kj_k
        sensible_change_kj += used_kj
        remaining_kj -= used_kj

    # Evaporation is limited by both available latent heat and vent capacity.
    if (
        temperature >= WATER_BOILING_TEMPERATURE_C - 1e-10
        and water > 0
        and remaining_kj > 0
    ):
        vent_capacity_kg = (
            spec.maximum_vent_mass_flow_kg_s * timestep_hours * 3600.0
        )
        energy_limited_kg = remaining_kj / WATER_LATENT_HEAT_KJ_KG
        vapor_kg = min(water, vent_capacity_kg, energy_limited_kg)
        latent_kj = vapor_kg * WATER_LATENT_HEAT_KJ_KG
        steam_superheat_kj = (
            vapor_kg * STEAM_CP_KJ_KG_K
            * (spec.steam_outlet_temperature_c - WATER_BOILING_TEMPERATURE_C)
        )
        # Superheat is applied only if the latent duty and vent limit are met.
        total_vapor_kj = latent_kj + steam_superheat_kj
        if total_vapor_kj > remaining_kj:
            vapor_kg = remaining_kj / (
                WATER_LATENT_HEAT_KJ_KG
                + STEAM_CP_KJ_KG_K
                * (spec.steam_outlet_temperature_c - WATER_BOILING_TEMPERATURE_C)
            )
            latent_kj = vapor_kg * WATER_LATENT_HEAT_KJ_KG
            steam_superheat_kj = (
                vapor_kg * STEAM_CP_KJ_KG_K
                * (spec.steam_outlet_temperature_c - WATER_BOILING_TEMPERATURE_C)
            )
            total_vapor_kj = latent_kj + steam_superheat_kj
        vapor_out_kj += total_vapor_kj
        remaining_kj -= total_vapor_kj
        water -= vapor_kg

    # Once dry, the remaining heat raises dry-sand temperature above 100 °C.
    if water <= 1e-12 and remaining_kj > 0:
        dry_capacity_kj_k = (
            spec.dry_sand_mass_kg * spec.dry_sand_cp_kj_kg_k
        )
        maximum_sensible_kj = max(
            0.0,
            dry_capacity_kj_k * (spec.maximum_sand_temperature_c - temperature),
        )
        used_kj = min(remaining_kj, maximum_sensible_kj)
        temperature += used_kj / dry_capacity_kj_k
        sensible_change_kj += used_kj
        remaining_kj -= used_kj

    # If vent capacity is the bottleneck, energy is not silently converted to
    # pressure: the unaccepted portion is reported as unused heat.
    unused_kj = max(0.0, remaining_kj)
    new_state = SandMoistureState(
        sand_temperature_c=temperature,
        liquid_water_kg=max(0.0, water),
        cumulative_vapor_kg=state.cumulative_vapor_kg + vapor_kg,
    )
    residual_kj = heat_kj - sensible_change_kj - vapor_out_kj - unused_kj
    status = (
        "VENT_CAPACITY_LIMIT"
        if water > 0 and temperature >= 100.0 and unused_kj > 1e-9
        else (
            "MAXIMUM_SAND_TEMPERATURE_LIMIT"
            if temperature >= spec.maximum_sand_temperature_c - 1e-9
            and unused_kj > 1e-9
            else ("DRY" if water <= 1e-12 else "EVAPORATING_OR_HEATING")
        )
    )
    return SandMoistureStep(
        state=new_state,
        heat_input_kwh_th=heat_input_kwh_th,
        sensible_storage_change_kwh_th=sensible_change_kj / 3600.0,
        vapor_enthalpy_out_kwh_th=vapor_out_kj / 3600.0,
        vapor_generated_kg=vapor_kg,
        vapor_rate_kg_s=vapor_kg / (timestep_hours * 3600.0),
        unused_heat_kwh_th=unused_kj / 3600.0,
        energy_balance_residual_kwh=residual_kj / 3600.0,
        status=status,
    )
