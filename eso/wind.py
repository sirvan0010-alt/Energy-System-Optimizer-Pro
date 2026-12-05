"""Transparent wind-turbine generation model driven by a manufacturer power curve.

Wind speeds are measured at a known reference height and extrapolated to hub
height with a configurable power law. The supplied power curve is assumed to
represent electrical output at the turbine terminals; downstream electrical
losses are applied separately. No generic turbine curve is invented.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from math import isfinite


@dataclass(frozen=True)
class WindTurbineSpec:
    """Generic wind turbine archetype.

    power_curve_kw contains (wind_speed_m_s, electrical_power_kw) points from
    the manufacturer or a documented test source. It must include a zero-power
    point at or below cut-in and cover the operating range through cut-out.
    """

    rated_power_kw: float
    hub_height_m: float
    power_curve_kw: tuple[tuple[float, float], ...]
    cut_in_speed_m_s: float
    rated_speed_m_s: float
    cut_out_speed_m_s: float
    rotor_diameter_m: float | None = None
    turbine_count: int = 1

    def validate(self) -> None:
        for name in ("rated_power_kw", "hub_height_m", "cut_in_speed_m_s",
                     "rated_speed_m_s", "cut_out_speed_m_s"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if not (self.cut_in_speed_m_s < self.rated_speed_m_s < self.cut_out_speed_m_s):
            raise ValueError("wind speeds must satisfy cut-in < rated < cut-out")
        if self.turbine_count < 1:
            raise ValueError("turbine_count must be >= 1")
        if self.rotor_diameter_m is not None and (
            not isfinite(self.rotor_diameter_m) or self.rotor_diameter_m <= 0
        ):
            raise ValueError("rotor_diameter_m must be finite and > 0")
        if len(self.power_curve_kw) < 3:
            raise ValueError("power_curve_kw must contain at least three points")
        previous_speed = -1.0
        maximum_power = 0.0
        for speed, power in self.power_curve_kw:
            if not isfinite(speed) or speed < 0:
                raise ValueError("power-curve wind speeds must be finite and >= 0")
            if not isfinite(power) or power < 0:
                raise ValueError("power-curve powers must be finite and >= 0")
            if speed <= previous_speed:
                raise ValueError("power-curve wind speeds must be strictly increasing")
            previous_speed = speed
            maximum_power = max(maximum_power, power)
        if maximum_power <= 0:
            raise ValueError("power curve must contain positive electrical output")
        if maximum_power > self.rated_power_kw * 1.02:
            raise ValueError("power curve exceeds rated_power_kw by more than 2%")
        if self.power_curve_kw[0][1] != 0:
            raise ValueError("power curve must begin with a zero-output point")
        if not any(speed >= self.cut_out_speed_m_s for speed, _ in self.power_curve_kw):
            raise ValueError("power curve must include a point at or above cut-out speed")


@dataclass(frozen=True)
class WindHour:
    measured_wind_speed_m_s: float
    hub_wind_speed_m_s: float
    turbine_power_kw: float
    electrical_output_kw: float
    generated_energy_kwh: float
    availability: float


@dataclass(frozen=True)
class WindSimulation:
    hours: tuple[WindHour, ...]
    total_energy_kwh: float
    peak_electrical_power_kw: float
    capacity_factor: float
    timestep_hours: float


def _interpolate_power(speed: float, curve: tuple[tuple[float, float], ...],
                       cut_in: float, cut_out: float) -> float:
    if speed < cut_in or speed >= cut_out:
        return 0.0
    for (v0, p0), (v1, p1) in pairwise(curve):
        if v0 <= speed <= v1:
            fraction = (speed - v0) / (v1 - v0)
            return p0 + fraction * (p1 - p0)
    return 0.0


def simulate_wind_generation(
    wind_speed_m_s: Sequence[float],
    spec: WindTurbineSpec,
    *,
    timestep_hours: float = 1.0,
    measurement_height_m: float | None = None,
    wind_shear_exponent: float = 0.14,
    availability: Sequence[float] | None = None,
    downstream_electrical_loss_fraction: float = 0.0,
) -> WindSimulation:
    """Simulate chronological electrical generation from hub-height wind.

    The power curve is electrical turbine-terminal output. The optional
    downstream loss covers cabling/transformer losses only, not turbine
    aerodynamic, drivetrain or generator losses already represented by it.
    Availability is a [0, 1] multiplier for each interval (maintenance/faults).
    """
    spec.validate()
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    reference_height = spec.hub_height_m if measurement_height_m is None else measurement_height_m
    if not isfinite(reference_height) or reference_height <= 0:
        raise ValueError("measurement_height_m must be finite and > 0")
    if reference_height != spec.hub_height_m and (
        not isfinite(wind_shear_exponent) or not 0 <= wind_shear_exponent <= 1
    ):
        raise ValueError("wind_shear_exponent must be finite and in [0, 1]")
    if not isfinite(downstream_electrical_loss_fraction) or not (
        0 <= downstream_electrical_loss_fraction < 1
    ):
        raise ValueError("downstream_electrical_loss_fraction must be in [0, 1)")
    if availability is None:
        availability = [1.0] * len(wind_speed_m_s)
    if len(availability) != len(wind_speed_m_s):
        raise ValueError("availability must match wind_speed_m_s length")

    rows: list[WindHour] = []
    total = peak = 0.0
    for index, (raw_speed, avail) in enumerate(zip(wind_speed_m_s, availability)):
        speed = float(raw_speed)
        avail = float(avail)
        if not isfinite(speed) or speed < 0:
            raise ValueError(f"wind_speed_m_s[{index}] must be finite and >= 0")
        if not isfinite(avail) or not 0 <= avail <= 1:
            raise ValueError(f"availability[{index}] must be finite and in [0, 1]")
        hub_speed = speed * (spec.hub_height_m / reference_height) ** wind_shear_exponent
        unit_power = min(spec.rated_power_kw, _interpolate_power(
            hub_speed, spec.power_curve_kw, spec.cut_in_speed_m_s, spec.cut_out_speed_m_s
        ))
        turbine_power = unit_power * spec.turbine_count * avail
        electrical_power = turbine_power * (1 - downstream_electrical_loss_fraction)
        energy = electrical_power * timestep_hours
        rows.append(WindHour(speed, hub_speed, turbine_power, electrical_power, energy, avail))
        total += energy
        peak = max(peak, electrical_power)

    rated_fleet_power = spec.rated_power_kw * spec.turbine_count
    possible_energy = rated_fleet_power * len(rows) * timestep_hours
    capacity_factor = total / possible_energy if possible_energy else 0.0
    return WindSimulation(tuple(rows), total, peak, capacity_factor, timestep_hours)
