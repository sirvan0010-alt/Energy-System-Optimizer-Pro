"""Fan performance curves and operating-point solver for sand-bed systems."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite

from .air_properties import air_properties_at_temperature
from .sand_battery import SandBedSpec, ergun_pressure_drop_pa


@dataclass(frozen=True)
class FanCurvePoint:
    volumetric_flow_m3_s: float
    pressure_rise_pa: float
    total_efficiency: float


@dataclass(frozen=True)
class SystemPressureLoss:
    """Quadratic pressure-loss element referenced to a stated volume flow."""

    name: str
    reference_flow_m3_s: float
    pressure_drop_pa_at_reference_flow: float

    def validate(self) -> None:
        if not self.name.strip():
            raise ValueError("pressure-loss element name must not be empty")
        if (
            not isfinite(self.reference_flow_m3_s)
            or self.reference_flow_m3_s <= 0
            or not isfinite(self.pressure_drop_pa_at_reference_flow)
            or self.pressure_drop_pa_at_reference_flow < 0
        ):
            raise ValueError("pressure-loss reference flow must be > 0 and pressure drop >= 0")

    def pressure_drop_at_flow(self, flow_m3_s: float) -> float:
        self.validate()
        if not isfinite(flow_m3_s) or flow_m3_s < 0:
            raise ValueError("flow_m3_s must be finite and >= 0")
        ratio = flow_m3_s / self.reference_flow_m3_s
        return self.pressure_drop_pa_at_reference_flow * ratio * ratio


@dataclass(frozen=True)
class FanPerformanceCurve:
    points: tuple[FanCurvePoint, ...]
    source_reference: str
    fan_model: str

    def validate(self) -> None:
        if len(self.points) < 2:
            raise ValueError("Fan curve requires at least two points")
        if not self.source_reference.strip() or not self.fan_model.strip():
            raise ValueError("Fan model and source reference must not be empty")
        previous_flow = -1.0
        previous_pressure = float("inf")
        for point in self.points:
            values = (
                point.volumetric_flow_m3_s,
                point.pressure_rise_pa,
                point.total_efficiency,
            )
            if any(not isfinite(value) for value in values):
                raise ValueError("Fan curve points must be finite")
            if point.volumetric_flow_m3_s < 0:
                raise ValueError("Fan volumetric flow must be >= 0")
            if point.volumetric_flow_m3_s <= previous_flow:
                raise ValueError("Fan flow points must be strictly increasing")
            if point.pressure_rise_pa < 0:
                raise ValueError("Fan pressure rise must be >= 0")
            if point.pressure_rise_pa > previous_pressure:
                raise ValueError("Fan pressure must be non-increasing with flow")
            if not 0 < point.total_efficiency <= 1:
                raise ValueError("Fan total efficiency must be in (0, 1]")
            previous_flow = point.volumetric_flow_m3_s
            previous_pressure = point.pressure_rise_pa

    @property
    def minimum_flow_m3_s(self) -> float:
        return self.points[0].volumetric_flow_m3_s

    @property
    def maximum_flow_m3_s(self) -> float:
        return self.points[-1].volumetric_flow_m3_s

    def performance_at_flow(self, flow_m3_s: float) -> tuple[float, float]:
        """Return pressure rise [Pa] and total efficiency at an in-range flow."""
        self.validate()
        if not isfinite(flow_m3_s):
            raise ValueError("flow_m3_s must be finite")
        if not self.minimum_flow_m3_s <= flow_m3_s <= self.maximum_flow_m3_s:
            raise ValueError("Flow is outside the supplied fan curve; extrapolation forbidden")
        for left, right in pairwise(self.points):
            if left.volumetric_flow_m3_s <= flow_m3_s <= right.volumetric_flow_m3_s:
                fraction = (
                    (flow_m3_s - left.volumetric_flow_m3_s)
                    / (right.volumetric_flow_m3_s - left.volumetric_flow_m3_s)
                )
                pressure = left.pressure_rise_pa + fraction * (
                    right.pressure_rise_pa - left.pressure_rise_pa
                )
                efficiency = left.total_efficiency + fraction * (
                    right.total_efficiency - left.total_efficiency
                )
                return pressure, efficiency
        return self.points[-1].pressure_rise_pa, self.points[-1].total_efficiency


@dataclass(frozen=True)
class FanOperatingPoint:
    volumetric_flow_m3_s: float
    mass_flow_kg_s: float
    pressure_rise_pa: float
    system_pressure_drop_pa: float
    total_efficiency: float
    electrical_power_kw: float
    pressure_residual_pa: float
    status: str


def solve_sand_bed_fan_operating_point(
    fan_curve: FanPerformanceCurve,
    bed: SandBedSpec,
    air_temperature_c: float,
    *,
    additional_system_pressure_drop_pa: float = 0.0,
    system_pressure_losses: tuple[SystemPressureLoss, ...] = (),
) -> FanOperatingPoint:
    """Find fan/system intersection using the Ergun bed pressure-drop model."""
    fan_curve.validate()
    bed.validate()
    if not isfinite(air_temperature_c):
        raise ValueError("air_temperature_c must be finite")
    if (
        not isfinite(additional_system_pressure_drop_pa)
        or additional_system_pressure_drop_pa < 0
    ):
        raise ValueError("additional_system_pressure_drop_pa must be finite and >= 0")

    if bed.use_temperature_dependent_air_properties:
        temperature_k = air_temperature_c + 273.15
        if temperature_k > 1200.0:
            raise ValueError("Air property source ends at 1200 K")
        density = air_properties_at_temperature(
            temperature_k,
            pressure_pa=bed.air_pressure_pa,
            allow_temperature_clamp=True,
        ).density_kg_m3
    else:
        density = bed.air_density_kg_m3

    for element in system_pressure_losses:
        element.validate()

    def pressure_residual(flow_m3_s: float) -> tuple[float, float, float]:
        mass_flow = flow_m3_s * density
        fan_pressure, efficiency = fan_curve.performance_at_flow(flow_m3_s)
        system_pressure = (
            ergun_pressure_drop_pa(
                mass_flow, bed, air_temperature_c=air_temperature_c
            )
            + additional_system_pressure_drop_pa
            + sum(element.pressure_drop_at_flow(flow_m3_s) for element in system_pressure_losses)
        )
        return fan_pressure - system_pressure, fan_pressure, efficiency

    low = fan_curve.minimum_flow_m3_s
    high = fan_curve.maximum_flow_m3_s
    low_residual, _, _ = pressure_residual(low)
    high_residual, _, _ = pressure_residual(high)
    if low_residual < 0 or high_residual > 0:
        return FanOperatingPoint(
            volumetric_flow_m3_s=0.0,
            mass_flow_kg_s=0.0,
            pressure_rise_pa=0.0,
            system_pressure_drop_pa=0.0,
            total_efficiency=0.0,
            electrical_power_kw=0.0,
            pressure_residual_pa=min(abs(low_residual), abs(high_residual)),
            status="NO_OPERATING_POINT_WITHIN_FAN_CURVE",
        )

    for _ in range(100):
        midpoint = 0.5 * (low + high)
        residual, _, _ = pressure_residual(midpoint)
        if residual > 0:
            low = midpoint
        else:
            high = midpoint
    flow = 0.5 * (low + high)
    residual, fan_pressure, efficiency = pressure_residual(flow)
    mass_flow = flow * density
    system_pressure = fan_pressure - residual
    electrical_power = fan_pressure * flow / efficiency / 1000.0
    return FanOperatingPoint(
        volumetric_flow_m3_s=flow,
        mass_flow_kg_s=mass_flow,
        pressure_rise_pa=fan_pressure,
        system_pressure_drop_pa=system_pressure,
        total_efficiency=efficiency,
        electrical_power_kw=electrical_power,
        pressure_residual_pa=residual,
        status="OK",
    )
