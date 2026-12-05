"""Residential thermal source models with explicit carrier and energy units.

These are transparent screening models. Manufacturer maps and certified
installation data must replace generic assumptions before detailed design.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite


@dataclass(frozen=True)
class HeatPumpSpec:
    """Air-source heat-pump screening model.

    cop_points_cop is a monotonic outdoor-temperature/COP map. Thermal output
    is limited by rated_capacity_kw_th; capacity derating is not modeled yet.
    """

    rated_capacity_kw_th: float
    cop_points_cop: tuple[tuple[float, float], ...]
    minimum_cop: float = 1.0

    def validate(self) -> None:
        if not isfinite(self.rated_capacity_kw_th) or self.rated_capacity_kw_th <= 0:
            raise ValueError("rated_capacity_kw_th must be finite and > 0")
        if not isfinite(self.minimum_cop) or self.minimum_cop < 1:
            raise ValueError("minimum_cop must be finite and >= 1")
        if len(self.cop_points_cop) < 2:
            raise ValueError("cop_points_cop must contain at least two points")
        previous = float("-inf")
        for temperature, cop in self.cop_points_cop:
            if not isfinite(temperature) or temperature <= previous:
                raise ValueError("COP map temperatures must be finite and strictly increasing")
            if not isfinite(cop) or cop < self.minimum_cop:
                raise ValueError("COP values must be finite and >= minimum_cop")
            previous = temperature

    def cop_at(self, outdoor_temperature_c: float) -> tuple[float, bool]:
        """Return COP and whether the map was clamped outside its range."""
        self.validate()
        if not isfinite(outdoor_temperature_c):
            raise ValueError("outdoor_temperature_c must be finite")
        points = self.cop_points_cop
        if outdoor_temperature_c <= points[0][0]:
            return points[0][1], outdoor_temperature_c < points[0][0]
        if outdoor_temperature_c >= points[-1][0]:
            return points[-1][1], outdoor_temperature_c > points[-1][0]
        for (t0, c0), (t1, c1) in pairwise(points):
            if t0 <= outdoor_temperature_c <= t1:
                fraction = (outdoor_temperature_c - t0) / (t1 - t0)
                return c0 + fraction * (c1 - c0), False
        raise RuntimeError("COP interpolation failed for a validated map")


@dataclass(frozen=True)
class ElectricBoilerSpec:
    rated_capacity_kw_th: float
    efficiency: float = 0.98

    def validate(self) -> None:
        if not isfinite(self.rated_capacity_kw_th) or self.rated_capacity_kw_th <= 0:
            raise ValueError("rated_capacity_kw_th must be finite and > 0")
        if not isfinite(self.efficiency) or not 0 < self.efficiency <= 1:
            raise ValueError("efficiency must be finite and in (0, 1]")


@dataclass(frozen=True)
class LpgBoilerSpec:
    """LPG boiler; fuel input is reported in kWh on an LHV basis, not litres."""

    rated_capacity_kw_th: float
    efficiency: float = 0.90

    def validate(self) -> None:
        if not isfinite(self.rated_capacity_kw_th) or self.rated_capacity_kw_th <= 0:
            raise ValueError("rated_capacity_kw_th must be finite and > 0")
        if not isfinite(self.efficiency) or not 0 < self.efficiency <= 1:
            raise ValueError("efficiency must be finite and in (0, 1]")


@dataclass(frozen=True)
class ThermalProduction:
    useful_heat_kwh_th: float
    electric_input_kwh_e: float = 0.0
    fuel_input_kwh_lhv: float = 0.0
    cop: float | None = None
    status: str = "OK"
    conversion_loss_kwh: float = 0.0
    ambient_heat_kwh_th: float = 0.0


def heat_pump_production(
    spec: HeatPumpSpec, requested_heat_kwh_th: float, timestep_hours: float,
    outdoor_temperature_c: float,
) -> ThermalProduction:
    spec.validate()
    _validate_request(requested_heat_kwh_th, timestep_hours)
    cop, clamped = spec.cop_at(outdoor_temperature_c)
    useful = min(requested_heat_kwh_th, spec.rated_capacity_kw_th * timestep_hours)
    return ThermalProduction(
        useful_heat_kwh_th=useful,
        electric_input_kwh_e=useful / cop,
        cop=cop,
        status="CLAMPED" if clamped else "OK",
        ambient_heat_kwh_th=max(0.0, useful - useful / cop),
    )


def electric_boiler_production(
    spec: ElectricBoilerSpec, requested_heat_kwh_th: float, timestep_hours: float,
) -> ThermalProduction:
    spec.validate()
    _validate_request(requested_heat_kwh_th, timestep_hours)
    useful = min(requested_heat_kwh_th, spec.rated_capacity_kw_th * timestep_hours)
    return ThermalProduction(
        useful_heat_kwh_th=useful,
        electric_input_kwh_e=useful / spec.efficiency,
        conversion_loss_kwh=useful / spec.efficiency - useful,
    )


def lpg_boiler_production(
    spec: LpgBoilerSpec, requested_heat_kwh_th: float, timestep_hours: float,
) -> ThermalProduction:
    spec.validate()
    _validate_request(requested_heat_kwh_th, timestep_hours)
    useful = min(requested_heat_kwh_th, spec.rated_capacity_kw_th * timestep_hours)
    return ThermalProduction(
        useful_heat_kwh_th=useful,
        fuel_input_kwh_lhv=useful / spec.efficiency,
        conversion_loss_kwh=useful / spec.efficiency - useful,
    )


def _validate_request(requested_heat_kwh_th: float, timestep_hours: float) -> None:
    if not isfinite(requested_heat_kwh_th) or requested_heat_kwh_th < 0:
        raise ValueError("requested_heat_kwh_th must be finite and >= 0")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
