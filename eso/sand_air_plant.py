"""Integrated fan, packed-bed and LMTD secondary-loop simulation.

The fan curve sets the air mass flow at each interval. The transient packed-bed
model calculates bed/air exchange. During discharge, the bed outlet air is
coupled to a single-phase secondary loop through the LMTD exchanger. Synthetic
fan curves are permitted only as explicit screening inputs.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from .air_properties import air_properties_at_temperature
from .fan_performance import (
    FanOperatingPoint,
    FanPerformanceCurve,
    SystemPressureLoss,
    solve_sand_bed_fan_operating_point,
)
from .heat_exchanger import HeatExchangerResult, calculate_lmtd_heat_exchanger
from .heat_exchanger_ntu import calculate_ntu_heat_exchanger
from .sand_battery import SandBedSimulation, SandBedSpec, simulate_sand_bed


@dataclass(frozen=True)
class SandAirPlantSpec:
    bed: SandBedSpec
    fan_curve: FanPerformanceCurve
    additional_system_pressure_drop_pa: float = 0.0
    system_pressure_losses: tuple[SystemPressureLoss, ...] = ()
    secondary_mass_flow_kg_s: float = 0.5
    secondary_specific_heat_j_kg_k: float = 4180.0
    exchanger_ua_w_k: float = 500.0
    exchanger_method: str = "lmtd"
    exchanger_minimum_approach_k: float = 5.0
    exchanger_maximum_heat_transfer_w: float | None = None

    def validate(self) -> None:
        self.bed.validate()
        self.fan_curve.validate()
        values = (
            self.additional_system_pressure_drop_pa,
            self.secondary_mass_flow_kg_s,
            self.secondary_specific_heat_j_kg_k,
            self.exchanger_ua_w_k,
            self.exchanger_minimum_approach_k,
        )
        if any(not isfinite(value) for value in values):
            raise ValueError("Plant inputs must be finite")
        if self.additional_system_pressure_drop_pa < 0:
            raise ValueError("additional_system_pressure_drop_pa must be >= 0")
        for element in self.system_pressure_losses:
            element.validate()
        if self.secondary_mass_flow_kg_s <= 0 or self.secondary_specific_heat_j_kg_k <= 0:
            raise ValueError("Secondary flow and cp must be > 0")
        if self.exchanger_ua_w_k < 0 or self.exchanger_minimum_approach_k < 0:
            raise ValueError("UA and minimum approach must be >= 0")
        if self.exchanger_method not in {"lmtd", "ntu"}:
            raise ValueError("exchanger_method must be 'lmtd' or 'ntu'")
        if self.exchanger_maximum_heat_transfer_w is not None and (
            not isfinite(self.exchanger_maximum_heat_transfer_w)
            or self.exchanger_maximum_heat_transfer_w < 0
        ):
            raise ValueError("exchanger maximum duty must be finite and >= 0")


@dataclass(frozen=True)
class SandAirPlantStep:
    fan_operating_point: FanOperatingPoint
    bed_step_index: int
    heat_exchanger: HeatExchangerResult | None
    useful_heat_delivered_kwh_th: float
    fan_electricity_kwh_e: float
    bed_to_air_heat_kwh_th: float
    status: str


@dataclass(frozen=True)
class SandAirPlantSimulation:
    bed_simulation: SandBedSimulation
    steps: tuple[SandAirPlantStep, ...]
    total_useful_heat_delivered_kwh_th: float
    total_fan_electricity_kwh_e: float
    total_pump_electricity_kwh_e: float
    warnings: tuple[str, ...]


def simulate_sand_air_plant(
    inlet_air_temperature_c: list[float] | tuple[float, ...],
    secondary_return_temperature_c: list[float] | tuple[float, ...],
    flow_direction: list[int] | tuple[int, ...],
    spec: SandAirPlantSpec,
    *,
    timestep_hours: float = 1.0,
) -> SandAirPlantSimulation:
    """Simulate a fan-driven bed and secondary heat delivery.

    Direction +1 charges the bed. Direction -1 discharges it and routes the
    hot bed outlet through the LMTD exchanger. One fan operating point is
    solved per interval at the inlet-air temperature; the current fan curve
    and Ergun model do not include transient filter fouling or duct dynamics.
    """
    spec.validate()
    count = len(inlet_air_temperature_c)
    if not (
        len(secondary_return_temperature_c) == count
        and len(flow_direction) == count
    ):
        raise ValueError("All input series must have equal lengths")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if any(direction not in (-1, 1) for direction in flow_direction):
        raise ValueError("flow_direction values must be +1 or -1")

    fan_points: list[FanOperatingPoint] = []
    mass_flows: list[float] = []
    for index, temperature in enumerate(inlet_air_temperature_c):
        if not isfinite(float(temperature)):
            raise ValueError(f"Invalid inlet air temperature at step {index}")
        point = solve_sand_bed_fan_operating_point(
            spec.fan_curve,
            spec.bed,
            float(temperature),
            additional_system_pressure_drop_pa=spec.additional_system_pressure_drop_pa,
            system_pressure_losses=spec.system_pressure_losses,
        )
        fan_points.append(point)
        mass_flows.append(point.mass_flow_kg_s if point.status == "OK" else 0.0)

    bed_result = simulate_sand_bed(
        inlet_air_temperature_c,
        mass_flows,
        spec.bed,
        timestep_hours=timestep_hours,
        flow_direction=flow_direction,
    )

    steps: list[SandAirPlantStep] = []
    warnings = list(bed_result.warnings)
    for index, (bed_step, fan_point, direction, return_temperature) in enumerate(
        zip(bed_result.steps, fan_points, flow_direction, secondary_return_temperature_c)
    ):
        if not isfinite(float(return_temperature)):
            raise ValueError(f"Invalid secondary return temperature at step {index}")
        exchanger_result = None
        useful_heat = 0.0
        bed_to_air_heat = (
            -bed_step.air_heat_to_solid_kwh_th if direction == -1 else 0.0
        )
        if direction == -1 and fan_point.status == "OK" and bed_to_air_heat > 0:
            hot_air_cp = spec.bed.air_specific_heat_j_kg_k
            if spec.bed.use_temperature_dependent_air_properties:
                hot_air_cp = air_properties_at_temperature(
                    bed_step.air_outlet_temperature_c + 273.15,
                    pressure_pa=spec.bed.air_pressure_pa,
                    allow_temperature_clamp=True,
                ).specific_heat_j_kg_k
            hot_capacity_rate = fan_point.mass_flow_kg_s * hot_air_cp
            if hot_capacity_rate > 0:
                maximum_duty = bed_to_air_heat * 3_600_000.0 / timestep_hours
                if spec.exchanger_maximum_heat_transfer_w is not None:
                    maximum_duty = min(
                        maximum_duty, spec.exchanger_maximum_heat_transfer_w
                    )
                exchanger_solver = (
                    calculate_ntu_heat_exchanger
                    if spec.exchanger_method == "ntu"
                    else calculate_lmtd_heat_exchanger
                )
                exchanger_result = exchanger_solver(
                    hot_inlet_temperature_c=bed_step.air_outlet_temperature_c,
                    cold_inlet_temperature_c=float(return_temperature),
                    hot_mass_flow_kg_s=fan_point.mass_flow_kg_s,
                    cold_mass_flow_kg_s=spec.secondary_mass_flow_kg_s,
                    hot_specific_heat_j_kg_k=hot_air_cp,
                    cold_specific_heat_j_kg_k=spec.secondary_specific_heat_j_kg_k,
                    ua_w_k=spec.exchanger_ua_w_k,
                    minimum_approach_k=spec.exchanger_minimum_approach_k,
                    maximum_heat_transfer_w=maximum_duty,
                )
                useful_heat = (
                    exchanger_result.heat_transfer_w * timestep_hours / 3_600_000.0
                )
        fan_electricity = fan_point.electrical_power_kw * timestep_hours
        if fan_point.status != "OK":
            warnings.append(
                f"FAN_NO_OPERATING_POINT: interval {index} has no intersection "
                "inside the supplied manufacturer curve; airflow set to zero."
            )
        status = (
            "FAN_NO_OPERATING_POINT"
            if fan_point.status != "OK"
            else bed_step.status
        )
        steps.append(SandAirPlantStep(
            fan_operating_point=fan_point,
            bed_step_index=index,
            heat_exchanger=exchanger_result,
            useful_heat_delivered_kwh_th=useful_heat,
            fan_electricity_kwh_e=fan_electricity,
            bed_to_air_heat_kwh_th=bed_to_air_heat,
            status=status,
        ))

    return SandAirPlantSimulation(
        bed_simulation=bed_result,
        steps=tuple(steps),
        total_useful_heat_delivered_kwh_th=sum(
            step.useful_heat_delivered_kwh_th for step in steps
        ),
        total_fan_electricity_kwh_e=sum(
            step.fan_electricity_kwh_e for step in steps
        ),
        total_pump_electricity_kwh_e=0.0,
        warnings=tuple(dict.fromkeys(warnings)),
    )
