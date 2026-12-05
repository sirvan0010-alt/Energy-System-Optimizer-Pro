"""Transient moisture heating, evaporation and vent-capacity screening model.

The model is an open/vented control volume. It accounts for sensible heating of
dry sand and liquid water, latent vaporisation, steam superheat and the
specified maximum vapor discharge. It does NOT calculate vessel pressure,
two-phase flow, condensation, local boiling, or certify a vent design. Dry-solid
sensible heating may use the imported, bounded cp(T) curve when measured data exist.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from .sand_properties import SandHeatCapacityCurve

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
    dry_sand_heat_capacity_curve: SandHeatCapacityCurve | None = None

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
        if self.dry_sand_heat_capacity_curve is not None:
            curve = self.dry_sand_heat_capacity_curve
            if (
                curve.minimum_temperature_c > self.initial_temperature_c
                or curve.maximum_temperature_c < self.maximum_sand_temperature_c
            ):
                raise ValueError(
                    "Dry-sand cp(T) curve must cover initial and maximum sand temperatures"
                )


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



def _dry_sand_enthalpy_delta_kj_kg(
    spec: SandMoistureSpec,
    start_temperature_c: float,
    end_temperature_c: float,
) -> float:
    curve = spec.dry_sand_heat_capacity_curve
    if curve is not None:
        return (
            curve.specific_enthalpy_kj_kg(end_temperature_c)
            - curve.specific_enthalpy_kj_kg(start_temperature_c)
        )
    return spec.dry_sand_cp_kj_kg_k * (
        end_temperature_c - start_temperature_c
    )


def _temperature_after_sensible_heat(
    spec: SandMoistureSpec,
    start_temperature_c: float,
    water_mass_kg: float,
    heat_kj: float,
    upper_temperature_c: float,
) -> tuple[float, float]:
    """Invert combined dry-sand cp(T) and liquid-water sensible enthalpy."""
    required_kj = (
        spec.dry_sand_mass_kg
        * _dry_sand_enthalpy_delta_kj_kg(
            spec, start_temperature_c, upper_temperature_c
        )
        + water_mass_kg * WATER_CP_KJ_KG_K
        * (upper_temperature_c - start_temperature_c)
    )
    used_kj = min(heat_kj, required_kj)
    if used_kj >= required_kj:
        return upper_temperature_c, required_kj
    low = start_temperature_c
    high = upper_temperature_c
    for _ in range(80):
        midpoint = (low + high) * 0.5
        enthalpy_kj = (
            spec.dry_sand_mass_kg
            * _dry_sand_enthalpy_delta_kj_kg(
                spec, start_temperature_c, midpoint
            )
            + water_mass_kg * WATER_CP_KJ_KG_K
            * (midpoint - start_temperature_c)
        )
        if enthalpy_kj < used_kj:
            low = midpoint
        else:
            high = midpoint
    return (low + high) * 0.5, used_kj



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
        temperature, used_kj = _temperature_after_sensible_heat(
            spec,
            temperature,
            water,
            remaining_kj,
            WATER_BOILING_TEMPERATURE_C,
        )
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
        maximum_sensible_kj = max(
            0.0,
            spec.dry_sand_mass_kg
            * _dry_sand_enthalpy_delta_kj(
                spec, temperature, spec.maximum_sand_temperature_c
            ),
        )
        used_kj = min(remaining_kj, maximum_sensible_kj)
        if spec.dry_sand_heat_capacity_curve is None:
            temperature += used_kj / (
                spec.dry_sand_mass_kg * spec.dry_sand_cp_kj_kg_k
            )
        else:
            current_enthalpy = (
                spec.dry_sand_heat_capacity_curve.specific_enthalpy_kj_kg(
                    temperature
                )
            )
            temperature = (
                spec.dry_sand_heat_capacity_curve
                .temperature_from_specific_enthalpy_kj_kg(
                    current_enthalpy + used_kj / spec.dry_sand_mass_kg
                )
            )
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
