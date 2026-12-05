"""Simulation-side hazard checks for sand thermal storage.

This module produces warnings and trip recommendations for scenario analysis.
It is not a certified safety controller and must never replace independent
hardware protection, pressure relief, or a validated PLC safety function.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class SandSafetyLimits:
    maximum_bed_temperature_c: float
    maximum_sheath_temperature_c: float
    maximum_vessel_pressure_pa: float
    maximum_temperature_gradient_k_m: float | None = None
    maximum_moisture_mass_fraction: float | None = None
    moisture_review_temperature_c: float = 100.0
    quartz_transition_warning_temperature_c: float = 550.0

    def validate(self) -> None:
        for name in (
            "maximum_bed_temperature_c",
            "maximum_sheath_temperature_c",
            "maximum_vessel_pressure_pa",
            "moisture_review_temperature_c",
            "quartz_transition_warning_temperature_c",
        ):
            value = getattr(self, name)
            if not isfinite(value):
                raise ValueError(f"{name} must be finite")
        if self.maximum_vessel_pressure_pa <= 0:
            raise ValueError("maximum_vessel_pressure_pa must be > 0")
        if self.maximum_temperature_gradient_k_m is not None and (
            not isfinite(self.maximum_temperature_gradient_k_m)
            or self.maximum_temperature_gradient_k_m <= 0
        ):
            raise ValueError("maximum_temperature_gradient_k_m must be > 0")
        if self.maximum_moisture_mass_fraction is not None and (
            not isfinite(self.maximum_moisture_mass_fraction)
            or not 0 <= self.maximum_moisture_mass_fraction <= 1
        ):
            raise ValueError("maximum_moisture_mass_fraction must be in [0, 1]")


@dataclass(frozen=True)
class SandSafetyOperatingState:
    bed_temperatures_c: tuple[float, ...]
    sheath_temperature_c: float
    vessel_pressure_pa: float
    air_mass_flow_kg_s: float
    heater_electrical_power_kw: float
    fan_running: bool
    moisture_mass_fraction: float | None = None
    sensor_validity: tuple[bool, ...] = ()


@dataclass(frozen=True)
class SandSafetyResult:
    status: str
    safe_to_operate: bool
    trip_reasons: tuple[str, ...]
    warnings: tuple[str, ...]
    maximum_bed_temperature_c: float | None
    maximum_adjacent_temperature_gradient_k_m: float | None


def evaluate_sand_safety(
    limits: SandSafetyLimits,
    state: SandSafetyOperatingState,
    *,
    node_spacing_m: float | None = None,
) -> SandSafetyResult:
    """Evaluate configured limits and missing-data hazards for one state."""
    limits.validate()
    trips: list[str] = []
    warnings: list[str] = []

    if not state.bed_temperatures_c:
        trips.append("NO_BED_TEMPERATURE_MEASUREMENTS")
        maximum_bed_temperature = None
        maximum_gradient = None
    elif any(not isfinite(value) for value in state.bed_temperatures_c):
        trips.append("INVALID_BED_TEMPERATURE_SENSOR")
        maximum_bed_temperature = None
        maximum_gradient = None
    else:
        maximum_bed_temperature = max(state.bed_temperatures_c)
        maximum_gradient = None
        if maximum_bed_temperature > limits.maximum_bed_temperature_c:
            trips.append("BED_TEMPERATURE_LIMIT_EXCEEDED")
        if maximum_bed_temperature >= limits.quartz_transition_warning_temperature_c:
            warnings.append("QUARTZ_PHASE_TRANSITION_REGION")
        if len(state.bed_temperatures_c) > 1:
            if node_spacing_m is None or not isfinite(node_spacing_m) or node_spacing_m <= 0:
                warnings.append("TEMPERATURE_GRADIENT_NOT_EVALUATED_NO_NODE_SPACING")
            else:
                maximum_gradient = max(
                    abs(a - b) / node_spacing_m
                    for a, b in zip(
                        state.bed_temperatures_c,
                        state.bed_temperatures_c[1:],
                    )
                )
                if (
                    limits.maximum_temperature_gradient_k_m is not None
                    and maximum_gradient > limits.maximum_temperature_gradient_k_m
                ):
                    trips.append("TEMPERATURE_GRADIENT_LIMIT_EXCEEDED")

    scalar_inputs = (
        ("sheath_temperature_c", state.sheath_temperature_c),
        ("vessel_pressure_pa", state.vessel_pressure_pa),
        ("air_mass_flow_kg_s", state.air_mass_flow_kg_s),
        ("heater_electrical_power_kw", state.heater_electrical_power_kw),
    )
    for name, value in scalar_inputs:
        if not isfinite(value):
            trips.append(f"INVALID_{name.upper()}")
    if state.vessel_pressure_pa <= 0:
        trips.append("INVALID_VESSEL_PRESSURE")
    if state.air_mass_flow_kg_s < 0:
        trips.append("INVALID_AIR_MASS_FLOW")
    if state.heater_electrical_power_kw < 0:
        trips.append("INVALID_HEATER_POWER")
    if not isinstance(state.fan_running, bool):
        trips.append("INVALID_FAN_STATUS")

    if isfinite(state.sheath_temperature_c) and (
        state.sheath_temperature_c > limits.maximum_sheath_temperature_c
    ):
        trips.append("SHEATH_TEMPERATURE_LIMIT_EXCEEDED")
    if isfinite(state.vessel_pressure_pa) and (
        state.vessel_pressure_pa > limits.maximum_vessel_pressure_pa
    ):
        trips.append("VESSEL_PRESSURE_LIMIT_EXCEEDED")
    if state.heater_electrical_power_kw > 0 and (
        state.air_mass_flow_kg_s <= 0 or not state.fan_running
    ):
        trips.append("HEATER_ENERGIZED_WITHOUT_CONFIRMED_AIRFLOW")

    if state.moisture_mass_fraction is None:
        if (
            maximum_bed_temperature is not None
            and maximum_bed_temperature >= limits.moisture_review_temperature_c
        ):
            warnings.append("MOISTURE_NOT_CHARACTERIZED_AT_HIGH_TEMPERATURE")
    elif (
        not isfinite(state.moisture_mass_fraction)
        or not 0 <= state.moisture_mass_fraction <= 1
    ):
        trips.append("INVALID_MOISTURE_MEASUREMENT")
    else:
        if (
            limits.maximum_moisture_mass_fraction is not None
            and state.moisture_mass_fraction > limits.maximum_moisture_mass_fraction
        ):
            trips.append("MOISTURE_LIMIT_EXCEEDED")
        if (
            state.moisture_mass_fraction > 0
            and maximum_bed_temperature is not None
            and maximum_bed_temperature >= limits.moisture_review_temperature_c
        ):
            warnings.append("MOISTURE_PRESENT_REQUIRES_VAPOUR_AND_PRESSURE_ASSESSMENT")

    if not state.sensor_validity:
        warnings.append("SENSOR_VALIDITY_NOT_PROVIDED")
    elif not all(state.sensor_validity):
        trips.append("SENSOR_VALIDITY_FAILURE")

    unique_trips = tuple(dict.fromkeys(trips))
    unique_warnings = tuple(dict.fromkeys(warnings))
    return SandSafetyResult(
        status="TRIP" if unique_trips else "WARNING" if unique_warnings else "OK",
        safe_to_operate=not unique_trips and not unique_warnings,
        trip_reasons=unique_trips,
        warnings=unique_warnings,
        maximum_bed_temperature_c=maximum_bed_temperature,
        maximum_adjacent_temperature_gradient_k_m=maximum_gradient,
    )
