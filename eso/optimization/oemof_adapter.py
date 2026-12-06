"""Production-facing oemof dispatch adapter.

The adapter optimizes only explicitly represented carriers. Electrical battery
dispatch is coupled iteratively to ESO's temperature-aware empirical lifecycle
model; ESO remains the physical replay authority. All power inputs are kW,
interval energies are kWh, prices are currency/kWh, and intervals are hourly.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite

import numpy as np
import pandas as pd

from eso.battery_lifecycle import (
    BatteryAgeingSpec,
    BatteryLifecycleSimulation,
    BatteryPowerDeratingCurve,
    BatteryThermalSpec,
    simulate_battery_lifecycle,
)
from eso.optimization.electric_heaters import ElectricHeaterSpec, validate_heater_bank
from eso.optimization.water_tank import (
    WaterTankOptimizationSpec,
    add_water_tank_components,
    add_water_tank_constraints,
    replay_water_tank_dispatch,
)
from eso.storage import BatterySpec
from eso.wind import WindTurbineSpec, simulate_wind_generation


def _series(
    name: str, values: Sequence[float], n: int, *, nonnegative: bool = True
) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.shape != (n,):
        raise ValueError(f"{name} must contain exactly {n} hourly values")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} contains NaN or infinite values")
    if nonnegative and np.any(array < 0):
        raise ValueError(f"{name} must be non-negative")
    return array


@dataclass(frozen=True)
class BatteryOptimizationSpec:
    """Explicit product/model inputs required to optimize an electrical battery.

    No chemistry-wide defaults are inferred. Thermal, ageing and power-curve
    coefficients must be supplied from a product source, measurement, literature
    or clearly labelled screening assumptions.
    """

    battery: BatterySpec
    thermal: BatteryThermalSpec
    ageing: BatteryAgeingSpec
    power_derating_curve: BatteryPowerDeratingCurve
    ambient_temperature_c: Sequence[float]
    initial_temperature_c: float
    wear_cost_per_kwh_dc: float
    max_iterations: int = 12
    convergence_tolerance_kwh: float = 1e-5

    def validate(self, n: int) -> dict[str, object]:
        self.battery.validate()
        self.thermal.validate()
        self.ageing.validate()
        self.power_derating_curve.validate()
        ambient = _series(
            "battery ambient_temperature_c", self.ambient_temperature_c, n,
            nonnegative=False,
        )
        if np.any(ambient <= -273.15):
            raise ValueError("battery ambient_temperature_c must be above absolute zero")
        if not isfinite(self.initial_temperature_c) or self.initial_temperature_c <= -273.15:
            raise ValueError("battery initial_temperature_c must be above absolute zero")
        if not isfinite(self.wear_cost_per_kwh_dc) or self.wear_cost_per_kwh_dc < 0:
            raise ValueError("wear_cost_per_kwh_dc must be finite and >= 0")
        if self.battery.max_charge_kw == 0 and self.battery.max_discharge_kw == 0:
            raise ValueError("Battery must have non-zero charge or discharge power")
        if (
            not isinstance(self.max_iterations, int)
            or isinstance(self.max_iterations, bool)
            or not 1 <= self.max_iterations <= 50
        ):
            raise ValueError("max_iterations must be an integer in [1, 50]")
        if (
            not isfinite(self.convergence_tolerance_kwh)
            or self.convergence_tolerance_kwh <= 0
        ):
            raise ValueError("convergence_tolerance_kwh must be finite and > 0")
        return {
            "ambient_temperature_c": ambient,
            "initial_temperature_c": float(self.initial_temperature_c),
        }


@dataclass(frozen=True)
class EVDepartureRequirement:
    """Minimum EV state of charge required after a selected hourly interval."""

    interval_index: int
    minimum_soc: float


@dataclass(frozen=True)
class EVOptimizationSpec:
    """One-way EV charging model with explicit connection and departure targets."""

    capacity_kwh: float
    initial_soc: float
    minimum_soc: float
    maximum_soc: float
    max_charge_kw: float
    charge_efficiency: float
    availability_fraction: Sequence[float]
    departure_requirements: Sequence[EVDepartureRequirement] = ()

    def validate(self, n: int) -> dict[str, object]:
        scalars = (
            self.capacity_kwh, self.initial_soc, self.minimum_soc,
            self.maximum_soc, self.max_charge_kw, self.charge_efficiency,
        )
        if any(not isfinite(value) for value in scalars):
            raise ValueError("EV specification values must be finite")
        if self.capacity_kwh <= 0 or self.max_charge_kw <= 0:
            raise ValueError("EV capacity_kwh and max_charge_kw must be > 0")
        if not 0 <= self.minimum_soc <= self.initial_soc <= self.maximum_soc <= 1:
            raise ValueError("EV SOC values must satisfy 0 <= minimum <= initial <= maximum <= 1")
        if not 0 < self.charge_efficiency <= 1:
            raise ValueError("EV charge_efficiency must be in (0, 1]")
        availability = _series(
            "EV availability_fraction", self.availability_fraction, n
        )
        if np.any(availability > 1):
            raise ValueError("EV availability_fraction must be <= 1")
        for requirement in self.departure_requirements:
            if (
                not isinstance(requirement.interval_index, int)
                or isinstance(requirement.interval_index, bool)
                or not 0 <= requirement.interval_index < n
            ):
                raise ValueError("EV departure interval_index must be in [0, n)")
            if (
                not isfinite(requirement.minimum_soc)
                or not self.minimum_soc <= requirement.minimum_soc <= self.maximum_soc
            ):
                raise ValueError("EV departure minimum_soc is outside configured SOC bounds")
        if len({r.interval_index for r in self.departure_requirements}) != len(
            self.departure_requirements
        ):
            raise ValueError("EV departure requirements must have unique interval_index values")
        return {"availability_fraction": availability}


@dataclass(frozen=True)
class DispatchInput:
    """Validated hourly dispatch boundary; no implicit unit conversions."""

    timestamps: Sequence[datetime]
    electric_demand_kw: Sequence[float]
    pv_available_kw: Sequence[float]
    grid_import_limit_kw: float
    grid_import_price_per_kwh: Sequence[float]
    wind_available_kw: Sequence[float] | None = None
    wind_turbine: WindTurbineSpec | None = None
    wind_speed_m_s: Sequence[float] | None = None
    wind_measurement_height_m: float | None = None
    wind_shear_exponent: float = 0.14
    wind_availability: Sequence[float] | None = None
    wind_downstream_electrical_loss_fraction: float = 0.0
    grid_export_limit_kw: float = 0.0
    grid_export_price_per_kwh: Sequence[float] | None = None
    heat_demand_kw: Sequence[float] | None = None
    heat_pump_cop: Sequence[float] | None = None
    heat_pump_max_thermal_kw: float | None = None
    battery: BatteryOptimizationSpec | None = None
    water_tank: WaterTankOptimizationSpec | None = None
    pv_dc_available_kw: Sequence[float] | None = None
    pv_dc_to_ac_efficiency: float | None = None
    pv_inverter_limit_kw: float | None = None
    electric_heaters: Sequence[ElectricHeaterSpec] = ()
    ev: EVOptimizationSpec | None = None

    def normalized(self) -> dict[str, object]:
        timestamps = pd.DatetimeIndex(self.timestamps)
        n = len(timestamps)
        if n not in (8760, 8784):
            raise ValueError("Annual dispatch requires 8760 or 8784 hourly intervals")
        if timestamps.tz is None:
            raise ValueError("timestamps must be timezone-aware")
        if not timestamps.is_monotonic_increasing or timestamps.has_duplicates:
            raise ValueError("timestamps must be strictly increasing and unique")
        deltas = timestamps[1:] - timestamps[:-1]
        if len(deltas) and not np.all(deltas == pd.Timedelta(hours=1)):
            raise ValueError("timestamps must have a continuous one-hour interval")
        if not isfinite(self.grid_import_limit_kw) or self.grid_import_limit_kw <= 0:
            raise ValueError("grid_import_limit_kw must be finite and > 0")
        if not isfinite(self.grid_export_limit_kw) or self.grid_export_limit_kw < 0:
            raise ValueError("grid_export_limit_kw must be finite and >= 0")
        if self.grid_export_limit_kw > 0 and self.grid_export_price_per_kwh is None:
            raise ValueError("grid_export_price_per_kwh is required when export is enabled")
        if self.grid_export_price_per_kwh is not None and self.grid_export_limit_kw <= 0:
            raise ValueError("grid_export_limit_kw must be > 0 when an export price is supplied")

        electric = _series("electric_demand_kw", self.electric_demand_kw, n)
        pv = _series("pv_available_kw", self.pv_available_kw, n)
        if self.wind_turbine is not None:
            if self.wind_available_kw is not None:
                raise ValueError(
                    "Supply either wind_available_kw or wind_turbine + wind_speed_m_s, not both"
                )
            if self.wind_speed_m_s is None:
                raise ValueError("wind_speed_m_s is required with wind_turbine")
            wind_speed = _series(
                "wind_speed_m_s", self.wind_speed_m_s, n
            )
            wind_availability = (
                _series("wind_availability", self.wind_availability, n)
                if self.wind_availability is not None else None
            )
            if wind_availability is not None and np.any(wind_availability > 1):
                raise ValueError("wind_availability must be <= 1")
            wind_simulation = simulate_wind_generation(
                wind_speed,
                self.wind_turbine,
                timestep_hours=1.0,
                measurement_height_m=self.wind_measurement_height_m,
                wind_shear_exponent=self.wind_shear_exponent,
                availability=wind_availability,
                downstream_electrical_loss_fraction=(
                    self.wind_downstream_electrical_loss_fraction
                ),
            )
            wind = np.asarray(
                [hour.electrical_output_kw for hour in wind_simulation.hours],
                dtype=float,
            )
        else:
            if any(value is not None for value in (
                self.wind_speed_m_s, self.wind_measurement_height_m,
                self.wind_availability,
            )) or self.wind_downstream_electrical_loss_fraction != 0.0:
                raise ValueError(
                    "wind speed, availability, height and losses require wind_turbine"
                )
            wind = (
                _series("wind_available_kw", self.wind_available_kw, n)
                if self.wind_available_kw is not None else np.zeros(n, dtype=float)
            )
        price = _series(
            "grid_import_price_per_kwh", self.grid_import_price_per_kwh, n,
            nonnegative=False,
        )
        export_price = (
            _series(
                "grid_export_price_per_kwh", self.grid_export_price_per_kwh, n,
                nonnegative=False,
            )
            if self.grid_export_price_per_kwh is not None else None
        )
        if self.heat_demand_kw is None and self.heat_pump_cop is not None:
            raise ValueError("heat_pump_cop cannot be supplied without heat_demand_kw")
        if self.heat_demand_kw is None and self.heat_pump_max_thermal_kw is not None:
            raise ValueError("heat_pump_max_thermal_kw requires heat_demand_kw")
        if self.heat_pump_max_thermal_kw is not None and self.heat_pump_cop is None:
            raise ValueError("heat_pump_max_thermal_kw requires heat_pump_cop")
        if self.heat_pump_max_thermal_kw is not None and (
            not isfinite(self.heat_pump_max_thermal_kw)
            or self.heat_pump_max_thermal_kw <= 0
        ):
            raise ValueError("heat_pump_max_thermal_kw must be finite and > 0")
        if self.heat_demand_kw is not None and self.heat_pump_cop is None and self.water_tank is None:
            raise ValueError("heat_demand_kw requires an explicit heat_pump_cop series unless a water_tank is supplied")
        if (
            self.water_tank is not None
            and self.heat_demand_kw is not None
            and self.heat_pump_cop is not None
            and self.heat_pump_max_thermal_kw is None
        ):
            raise ValueError(
                "heat_pump_max_thermal_kw is required when the heat pump can charge a water_tank"
            )
        heat = None
        cop = None
        if self.heat_demand_kw is not None:
            heat = _series("heat_demand_kw", self.heat_demand_kw, n)
            cop = (
                _series("heat_pump_cop", self.heat_pump_cop, n)
                if self.heat_pump_cop is not None else None
            )
            if cop is not None and np.any(cop <= 1.0):
                raise ValueError("heat_pump_cop must be > 1 for this heat-pump model")
        battery = self.battery.validate(n) if self.battery is not None else None
        ev = self.ev.validate(n) if self.ev is not None else None
        water_tank = (
            self.water_tank.validate(n) if self.water_tank is not None else None
        )
        dc_pv = _series("pv_dc_available_kw", self.pv_dc_available_kw, n) if self.pv_dc_available_kw is not None else None
        if self.electric_heaters and water_tank is None:
            raise ValueError("electric_heaters require a stratified water_tank")
        heater_data = validate_heater_bank(self.electric_heaters, n, self.water_tank.tank.node_count) if self.electric_heaters and self.water_tank is not None else []
        has_dc_heater = any(h.supply_type == "DC_PV" for h in self.electric_heaters)
        if has_dc_heater and dc_pv is None:
            raise ValueError("DC_PV heaters require an explicit pv_dc_available_kw profile")
        if dc_pv is not None and not has_dc_heater:
            raise ValueError("pv_dc_available_kw requires at least one DC_PV heater")
        if dc_pv is not None and np.any(pv > 1e-9):
            raise ValueError(
                "pv_available_kw must be zero when pv_dc_available_kw is supplied; "
                "use the shared DC bus and explicit inverter parameters to avoid double counting"
            )
        inverter_values = (
            self.pv_dc_to_ac_efficiency, self.pv_inverter_limit_kw
        )
        if dc_pv is None and any(value is not None for value in inverter_values):
            raise ValueError("PV DC inverter parameters require pv_dc_available_kw")
        if (self.pv_dc_to_ac_efficiency is None) != (self.pv_inverter_limit_kw is None):
            raise ValueError(
                "pv_dc_to_ac_efficiency and pv_inverter_limit_kw must be supplied together"
            )
        if self.pv_dc_to_ac_efficiency is not None:
            if (
                not isfinite(self.pv_dc_to_ac_efficiency)
                or not 0 < self.pv_dc_to_ac_efficiency <= 1
            ):
                raise ValueError("pv_dc_to_ac_efficiency must be in (0, 1]")
            if (
                not isfinite(self.pv_inverter_limit_kw)
                or self.pv_inverter_limit_kw <= 0
            ):
                raise ValueError("pv_inverter_limit_kw must be finite and > 0")
        if water_tank is not None and heat is None and not self.electric_heaters:
            raise ValueError("water_tank requires heat_demand_kw unless electric_heaters are configured")
        return {
            "timestamps": timestamps,
            "electric": electric,
            "pv": pv,
            "wind": wind,
            "price": price,
            "heat": heat,
            "cop": cop,
            "heat_pump_max_thermal_kw": self.heat_pump_max_thermal_kw,
            "grid_limit": float(self.grid_import_limit_kw),
            "grid_export_limit": float(self.grid_export_limit_kw),
            "grid_export_price": export_price,
            "battery": battery,
            "ev": ev,
            "water_tank": water_tank,
            "pv_dc": dc_pv,
            "pv_dc_to_ac_efficiency": self.pv_dc_to_ac_efficiency,
            "pv_inverter_limit_kw": self.pv_inverter_limit_kw,
            "heaters": heater_data,
        }


@dataclass(frozen=True)
class DispatchResult:
    timestamps: pd.DatetimeIndex
    pv_used_kw: np.ndarray
    wind_used_kw: np.ndarray
    grid_import_kw: np.ndarray
    grid_export_kw: np.ndarray
    pv_curtailment_kw: np.ndarray
    wind_curtailment_kw: np.ndarray
    electric_demand_kw: np.ndarray
    heat_pump_electric_kw: np.ndarray
    heat_delivered_kw: np.ndarray
    objective_cost: float
    max_electric_balance_residual_kw: float
    max_heat_balance_residual_kw: float
    battery_charge_kw: np.ndarray | None = None
    battery_discharge_kw: np.ndarray | None = None
    battery_soc: np.ndarray | None = None
    battery_stored_energy_kwh: np.ndarray | None = None
    battery_available_capacity_kwh: np.ndarray | None = None
    battery_state_of_health: np.ndarray | None = None
    battery_temperature_c: np.ndarray | None = None
    battery_power_derating_fraction: np.ndarray | None = None
    battery_capacity_fade_kwh: np.ndarray | None = None
    battery_conversion_loss_kwh: np.ndarray | None = None
    battery_efc_increment: np.ndarray | None = None
    battery_max_abs_energy_balance_residual_kwh: float = 0.0
    battery_max_abs_thermal_balance_residual_kwh: float = 0.0
    battery_optimization_iterations: int = 0
    water_tank_charge_kw_th: np.ndarray | None = None
    water_tank_discharge_kw_th: np.ndarray | None = None
    water_tank_node_temperatures_c: np.ndarray | None = None
    water_tank_stored_energy_kwh_th: np.ndarray | None = None
    water_tank_standing_loss_kwh_th: np.ndarray | None = None
    water_tank_max_abs_energy_balance_residual_kwh_th: float = 0.0
    water_tank_max_abs_temperature_error_c: float = 0.0
    electric_heater_power_kw: np.ndarray | None = None
    electric_heater_heat_kw_th: np.ndarray | None = None
    electric_heater_names: tuple[str, ...] = ()
    dc_pv_used_kw: np.ndarray | None = None
    dc_pv_to_ac_kw: np.ndarray | None = None
    dc_pv_curtailment_kw: np.ndarray | None = None
    ev_charge_kw: np.ndarray | None = None
    ev_stored_energy_kwh: np.ndarray | None = None
    ev_soc: np.ndarray | None = None
    ev_max_abs_energy_balance_residual_kwh: float = 0.0


def _lifecycle_replay(
    charge_kw: np.ndarray,
    discharge_kw: np.ndarray,
    battery_spec: BatteryOptimizationSpec,
    ambient: np.ndarray,
    initial_temperature: float,
) -> BatteryLifecycleSimulation:
    return simulate_battery_lifecycle(
        charge_kw,
        discharge_kw,
        ambient,
        battery_spec.battery,
        battery_spec.thermal,
        battery_spec.ageing,
        battery_spec.power_derating_curve,
        initial_temperature_c=initial_temperature,
        timestep_hours=1.0,
    )


def _conservative_derating(
    replay: BatteryLifecycleSimulation,
    battery_spec: BatteryOptimizationSpec,
) -> np.ndarray:
    values = []
    for step in replay.steps:
        next_fraction = battery_spec.power_derating_curve.fraction_at(step.temperature_c)
        if (
            step.temperature_c < battery_spec.thermal.minimum_operating_temperature_c
            or step.temperature_c > battery_spec.thermal.maximum_operating_temperature_c
            or next_fraction is None
        ):
            values.append(0.0)
        else:
            # Use the lower of the start- and end-of-interval limits. This
            # prevents an interval from heating past a limit before the next
            # hourly controller update.
            values.append(min(step.power_derating_fraction, next_fraction))
    return np.asarray(values, dtype=float)


def optimize_annual_dispatch(inputs: DispatchInput, *, solver: str = "highs") -> DispatchResult:
    """Solve annual least-cost dispatch and physically replay an optional battery.

    The battery LP uses a custom energy-state equation so capacity fade is
    applied after interval charge/discharge, matching ESO's lifecycle model.
    Temperature derating and cycle/calendar fade are updated by successive
    physical replays. A result is returned only after the final schedule is
    feasible in the lifecycle model and the coupled iteration has converged.
    """
    data = inputs.normalized()
    timestamps = data["timestamps"]
    electric = data["electric"]
    pv_available = data["pv"]
    wind_available = data["wind"]
    price = data["price"]
    heat = data["heat"]
    cop = data["cop"]
    n = len(timestamps)
    battery_spec = inputs.battery
    battery_data = data["battery"]
    ev_spec = inputs.ev
    ev_data = data["ev"]
    water_tank_spec = inputs.water_tank
    water_tank_data = data["water_tank"]
    heater_specs = tuple(inputs.electric_heaters)
    heater_data = data["heaters"]
    dc_pv_available = data["pv_dc"]
    pv_dc_to_ac_efficiency = data["pv_dc_to_ac_efficiency"]
    pv_inverter_limit_kw = data["pv_inverter_limit_kw"]

    # Keep the optional solver dependency out of the normal application import path.
    import pyomo.environ as po
    from oemof import solph

    derating = None
    available_capacity = None
    fade_fraction = None
    if battery_spec is not None and battery_data is not None:
        ambient = battery_data["ambient_temperature_c"]
        initial_temperature = battery_data["initial_temperature_c"]
        baseline = _lifecycle_replay(
            np.zeros(n), np.zeros(n), battery_spec, ambient, initial_temperature
        )
        derating = _conservative_derating(baseline, battery_spec)
        available_capacity = np.asarray(
            [step.available_capacity_kwh for step in baseline.steps], dtype=float
        )
        fade_fraction = np.asarray(
            [
                step.capacity_fade_kwh
                / (step.available_capacity_kwh + step.capacity_fade_kwh)
                if step.capacity_fade_kwh > 0 else 0.0
                for step in baseline.steps
            ],
            dtype=float,
        )

    final = None
    final_replay = None
    iterations = 0
    max_iterations = battery_spec.max_iterations if battery_spec is not None else 1
    tolerance = (
        battery_spec.convergence_tolerance_kwh if battery_spec is not None else 1e-7
    )

    for iteration in range(1, max_iterations + 1):
        electricity_bus = solph.Bus(label="electricity")
        nodes = [electricity_bus]
        pv_capacity_kw = max(float(np.max(pv_available)), 1e-12)
        pv_profile = pv_available / pv_capacity_kw
        pv = solph.components.Source(
            label="pv",
            outputs={electricity_bus: solph.Flow(
                nominal_capacity=pv_capacity_kw,
                maximum=pv_profile,
                variable_costs=0.0,
            )},
        )
        grid = solph.components.Source(
            label="grid",
            outputs={electricity_bus: solph.Flow(
                nominal_capacity=float(data["grid_limit"]),
                variable_costs=price,
            )},
        )
        grid_export = None
        if data["grid_export_limit"] > 0:
            grid_export = solph.components.Sink(
                label="grid_export",
                inputs={electricity_bus: solph.Flow(
                    nominal_capacity=float(data["grid_export_limit"]),
                    variable_costs=-data["grid_export_price"],
                )},
            )
        electric_capacity_kw = max(float(np.max(electric)), 1e-12)
        electric_profile = electric / electric_capacity_kw
        electric_load = solph.components.Sink(
            label="electric_load",
            inputs={electricity_bus: solph.Flow(
                nominal_capacity=electric_capacity_kw, fix=electric_profile
            )},
        )
        wind_capacity_kw = max(float(np.max(wind_available)), 1e-12)
        wind_profile = wind_available / wind_capacity_kw
        wind_source = solph.components.Source(
            label="wind",
            outputs={electricity_bus: solph.Flow(
                nominal_capacity=wind_capacity_kw,
                maximum=wind_profile,
                variable_costs=0.0,
            )},
        )
        nodes.extend((pv, wind_source, grid, electric_load))
        ev_charge = None
        if ev_spec is not None and ev_data is not None:
            ev_charge = solph.components.Sink(
                label="ev_charge",
                inputs={electricity_bus: solph.Flow(
                    nominal_capacity=ev_spec.max_charge_kw,
                    maximum=ev_data["availability_fraction"],
                )},
            )
            nodes.append(ev_charge)
        if grid_export is not None:
            nodes.append(grid_export)
        heat_bus = None
        hp = None
        heat_load = None
        dc_bus = None
        dc_pv_source = None
        dc_pv_inverter = None
        heater_components = []
        heater_inputs_by_node = ([[] for _ in range(water_tank_spec.tank.node_count)] if water_tank_spec is not None and heater_specs else None)
        if heat is not None or water_tank_spec is not None:
            heat_bus = solph.Bus(label="heat")
            if cop is not None:
                heat_pump_output_flow = (
                    solph.Flow(
                        nominal_capacity=float(data["heat_pump_max_thermal_kw"])
                    )
                    if data["heat_pump_max_thermal_kw"] is not None
                    else solph.Flow()
                )
                hp = solph.components.Converter(
                    label="heat_pump", inputs={electricity_bus: solph.Flow()},
                    outputs={heat_bus: heat_pump_output_flow},
                    conversion_factors={heat_bus: cop},
                )
                nodes.append(hp)
            if heat is not None:
                heat_capacity_kw = max(float(np.max(heat)), 1e-12)
                heat_profile = heat / heat_capacity_kw
                heat_load = solph.components.Sink(
                    label="heat_load", inputs={heat_bus: solph.Flow(
                        nominal_capacity=heat_capacity_kw, fix=heat_profile
                    )},
                )
                nodes.append(heat_load)
            nodes.append(heat_bus)

        if any(heater.supply_type == "DC_PV" for heater in heater_specs):
            dc_bus = solph.Bus(label="pv_dc")
            dc_capacity_kw = max(float(np.max(dc_pv_available)), 1e-12)
            dc_profile = dc_pv_available / dc_capacity_kw
            dc_pv_source = solph.components.Source(
                label="pv_dc_source", outputs={dc_bus: solph.Flow(
                    nominal_capacity=dc_capacity_kw, maximum=dc_profile, variable_costs=0.0,
                )},
            )
            nodes.extend((dc_bus, dc_pv_source))
            if pv_dc_to_ac_efficiency is not None:
                dc_pv_inverter = solph.components.Converter(
                    label="pv_dc_inverter",
                    inputs={dc_bus: solph.Flow()},
                    outputs={electricity_bus: solph.Flow(
                        nominal_capacity=float(pv_inverter_limit_kw)
                    )},
                    conversion_factors={
                        electricity_bus: float(pv_dc_to_ac_efficiency)
                    },
                )
                nodes.append(dc_pv_inverter)

        for index, heater in enumerate(heater_specs):
            supply_bus = electricity_bus if heater.supply_type == "AC_GRID" else dc_bus
            availability = heater_data[index]["availability_fraction"]
            maximum = availability if availability is not None else np.ones(n)
            sink = solph.components.Sink(
                label=f"electric_heater_{index}", inputs={supply_bus: solph.Flow(
                    nominal_capacity=heater.rated_power_kw, maximum=maximum,
                )},
            )
            nodes.append(sink)
            heater_components.append((heater, supply_bus, sink))
            heater_inputs_by_node[heater.node_index].append((supply_bus, sink, heater.efficiency))

        water_tank_components = None
        if water_tank_spec is not None and heat_bus is not None:
            water_tank_components = add_water_tank_components(
                solph, heat_bus, water_tank_spec
            )
            nodes.extend(water_tank_components[0])
            nodes.extend(water_tank_components[1])

        battery_charge = None
        battery_discharge = None
        if battery_spec is not None:
            charge_rating = max(battery_spec.battery.max_charge_kw, 1e-12)
            discharge_rating = max(battery_spec.battery.max_discharge_kw, 1e-12)
            charge_cost = (
                battery_spec.wear_cost_per_kwh_dc
                * battery_spec.battery.charge_efficiency
            )
            discharge_cost = (
                battery_spec.wear_cost_per_kwh_dc
                / battery_spec.battery.discharge_efficiency
            )
            battery_charge = solph.components.Sink(
                label="battery_charge",
                inputs={electricity_bus: solph.Flow(
                    nominal_capacity=charge_rating,
                    maximum=derating,
                    variable_costs=charge_cost,
                )},
            )
            battery_discharge = solph.components.Source(
                label="battery_discharge",
                outputs={electricity_bus: solph.Flow(
                    nominal_capacity=discharge_rating,
                    maximum=derating,
                    variable_costs=discharge_cost,
                )},
            )
            nodes.extend((battery_charge, battery_discharge))

        # oemof indexes interval boundaries: N hourly flows require N+1
        # timestamps. DispatchInput timestamps are the N interval start times.
        oemof_timeindex = timestamps.append(
            pd.DatetimeIndex([timestamps[-1] + pd.Timedelta(hours=1)])
        )
        energy_system = solph.EnergySystem(
            timeindex=oemof_timeindex, infer_last_interval=False
        )
        energy_system.add(*nodes)
        model = solph.Model(energy_system)

        if water_tank_spec is not None and water_tank_components is not None:
            add_water_tank_constraints(
                model, po, heat_bus, water_tank_components, water_tank_spec,
                water_tank_data["ambient_temperature_c"],
                heater_inputs_by_node=heater_inputs_by_node,
            )

        if ev_spec is not None and ev_charge is not None:
            model.EVStoredEnergy = po.Var(
                model.TIMESTEPS, domain=po.NonNegativeReals
            )
            def ev_energy_balance_rule(
                m, t, ev_spec=ev_spec, electricity_bus=electricity_bus,
                ev_charge=ev_charge,
            ):
                previous = (
                    ev_spec.capacity_kwh * ev_spec.initial_soc
                    if t == 0 else m.EVStoredEnergy[t - 1]
                )
                return m.EVStoredEnergy[t] == (
                    previous
                    + m.flow[(electricity_bus, ev_charge), t]
                    * ev_spec.charge_efficiency
                )

            model.EnergyVehicleBalance = po.Constraint(
                model.TIMESTEPS, rule=ev_energy_balance_rule
            )
            model.EVMinimumEnergy = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t: m.EVStoredEnergy[t]
                >= ev_spec.capacity_kwh * ev_spec.minimum_soc,
            )
            model.EVMaximumEnergy = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t: m.EVStoredEnergy[t]
                <= ev_spec.capacity_kwh * ev_spec.maximum_soc,
            )
            model.EVDepartureRequirements = po.ConstraintList()
            for requirement in ev_spec.departure_requirements:
                model.EVDepartureRequirements.add(
                    model.EVStoredEnergy[requirement.interval_index]
                    >= ev_spec.capacity_kwh * requirement.minimum_soc
                )

        if grid_export is not None:
            model.GridImportMode = po.Var(model.TIMESTEPS, domain=po.Binary)
            def grid_import_exclusive_rule(
                m, t, grid=grid, electricity_bus=electricity_bus,
                grid_limit=float(data["grid_limit"]),
            ):
                return m.flow[(grid, electricity_bus), t] <= (
                    grid_limit * m.GridImportMode[t]
                )

            def grid_export_exclusive_rule(
                m, t, electricity_bus=electricity_bus,
                grid_export=grid_export,
                export_limit=float(data["grid_export_limit"]),
            ):
                return m.flow[(electricity_bus, grid_export), t] <= (
                    export_limit * (1 - m.GridImportMode[t])
                )

            model.GridImportExclusive = po.Constraint(
                model.TIMESTEPS, rule=grid_import_exclusive_rule
            )
            model.GridExportExclusive = po.Constraint(
                model.TIMESTEPS, rule=grid_export_exclusive_rule
            )

        if battery_spec is not None:
            battery = battery_spec.battery
            model.BatteryStoredEnergy = po.Var(
                model.TIMESTEPS, domain=po.NonNegativeReals
            )
            model.BatteryChargeMode = po.Var(
                model.TIMESTEPS, domain=po.Binary
            )

            def storage_balance_rule(
                m, t, battery=battery, electricity_bus=electricity_bus,
                battery_charge=battery_charge, battery_discharge=battery_discharge,
                fade_fraction=fade_fraction,
            ):
                previous = (
                    battery.capacity_kwh * battery.initial_soc
                    if t == 0 else m.BatteryStoredEnergy[t - 1]
                )
                charge_flow = m.flow[(electricity_bus, battery_charge), t]
                discharge_flow = m.flow[(battery_discharge, electricity_bus), t]
                post_dispatch = (
                    previous
                    + charge_flow * battery.charge_efficiency
                    - discharge_flow / battery.discharge_efficiency
                )
                return m.BatteryStoredEnergy[t] == (
                    post_dispatch * (1.0 - float(fade_fraction[t]))
                )

            model.BatteryStoredEnergyBalance = po.Constraint(
                model.TIMESTEPS, rule=storage_balance_rule
            )
            model.BatteryMinimumEnergy = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t, battery=battery, available_capacity=available_capacity: (
                    m.BatteryStoredEnergy[t]
                    >= battery.min_soc * float(available_capacity[t])
                ),
            )
            model.BatteryMaximumEnergy = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t, battery=battery, available_capacity=available_capacity: (
                    m.BatteryStoredEnergy[t]
                    <= battery.max_soc * float(available_capacity[t])
                ),
            )
            model.BatteryChargeDischargeExclusion = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t, electricity_bus=electricity_bus,
                battery_charge=battery_charge, battery=battery, derating=derating: (
                    m.flow[(electricity_bus, battery_charge), t]
                    <= battery.max_charge_kw * float(derating[t]) * m.BatteryChargeMode[t]
                ),
            )
            model.BatteryDischargeExclusion = po.Constraint(
                model.TIMESTEPS,
                rule=lambda m, t, battery_discharge=battery_discharge,
                electricity_bus=electricity_bus, battery=battery, derating=derating: (
                    m.flow[(battery_discharge, electricity_bus), t]
                    <= battery.max_discharge_kw * float(derating[t])
                    * (1 - m.BatteryChargeMode[t])
                ),
            )

        results = model.solve(solver=solver)
        flows = results["flow"]

        def flow(source, target, flows=flows) -> np.ndarray:
            values = flows[(source, target)].to_numpy(dtype=float)
            if values.shape != (n,) or not np.isfinite(values).all():
                raise RuntimeError(f"Invalid optimized flow {source} -> {target}")
            if np.min(values) < -1e-8:
                raise RuntimeError(
                    f"Optimizer returned a materially negative flow {source} -> {target}"
                )
            # HiGHS may leave tiny negative feasibility residuals (for example
            # -1e-15 kW) on variables constrained to be non-negative. Remove
            # only numerical noise before physical replay; larger violations
            # are rejected above.
            return np.maximum(values, 0.0)

        pv_used = flow("pv", "electricity")
        wind_used = flow("wind", "electricity")
        grid_import = flow("grid", "electricity")
        grid_export_kw = (
            flow("electricity", "grid_export") if grid_export is not None else np.zeros(n)
        )
        ev_charge_kw = flow("electricity", "ev_charge") if ev_charge is not None else None
        ev_stored_energy_kwh = (
            np.asarray([po.value(model.EVStoredEnergy[t]) for t in model.TIMESTEPS], dtype=float)
            if ev_charge is not None else None
        )
        electric_load_result = flow("electricity", "electric_load")
        hp_electric = np.zeros(n, dtype=float)
        heat_delivered = np.zeros(n, dtype=float)
        if hp is not None:
            hp_electric = flow("electricity", "heat_pump")
            heat_delivered = flow("heat_pump", "heat")
        if heat_load is not None:
            heat_load_result = flow("heat", "heat_load")
        else:
            heat_load_result = np.zeros(n, dtype=float)
        if hp is not None and heat_load is not None:
            heat_residual = heat_delivered - heat_load_result
            max_heat_residual = float(np.max(np.abs(heat_residual)))
        else:
            max_heat_residual = 0.0

        heater_power = np.column_stack([flow(bus, sink) for _, bus, sink in heater_components]) if heater_components else np.zeros((n, 0), dtype=float)
        heater_heat = heater_power * np.asarray([heater.efficiency for heater, _, _ in heater_components], dtype=float)[None, :] if heater_components else np.zeros((n, 0), dtype=float)
        heater_heat_by_node = np.zeros((n, water_tank_spec.tank.node_count), dtype=float) if heater_components else None
        for column, (heater, _, _) in enumerate(heater_components):
            heater_heat_by_node[:, heater.node_index] += heater_heat[:, column]
        dc_pv_used = flow(dc_pv_source, dc_bus) if dc_pv_source is not None else np.zeros(n)
        dc_pv_to_ac_kw = (
            flow(dc_pv_inverter, electricity_bus)
            if dc_pv_inverter is not None else np.zeros(n)
        )
        dc_pv_to_ac_input_kw = (
            flow(dc_bus, dc_pv_inverter)
            if dc_pv_inverter is not None else np.zeros(n)
        )
        water_tank_replay = None
        if water_tank_spec is not None and water_tank_components is not None:
            water_tank_replay = replay_water_tank_dispatch(
                flows, model, heat_bus, water_tank_components, water_tank_spec,
                water_tank_data["ambient_temperature_c"],
                heater_heat_kw_th=heater_heat_by_node,
            )
            heat_bus_charge = np.sum(water_tank_replay.charge_power_kw_th, axis=1) - (np.sum(heater_heat_by_node, axis=1) if heater_heat_by_node is not None else 0.0)
            water_heat_residual = heat_delivered + np.sum(water_tank_replay.discharge_power_kw_th, axis=1) - heat_load_result - heat_bus_charge
            max_heat_residual = float(np.max(np.abs(water_heat_residual)))

        battery_charge_kw = None
        battery_discharge_kw = None
        battery_soc = None
        replay = None
        if battery_spec is not None:
            battery_charge_kw = flow("electricity", "battery_charge")
            battery_discharge_kw = flow("battery_discharge", "electricity")
            battery_soc = np.asarray(
                [po.value(model.BatteryStoredEnergy[t]) for t in model.TIMESTEPS],
                dtype=float,
            )
            replay = _lifecycle_replay(
                battery_charge_kw,
                battery_discharge_kw,
                battery_spec,
                battery_data["ambient_temperature_c"],
                battery_data["initial_temperature_c"],
            )
            accepted_charge = np.asarray(
                [step.charge_ac_kwh for step in replay.steps], dtype=float
            )
            accepted_discharge = np.asarray(
                [step.discharge_ac_kwh for step in replay.steps], dtype=float
            )
            requested_error = max(
                float(np.max(np.abs(battery_charge_kw - accepted_charge))),
                float(np.max(np.abs(battery_discharge_kw - accepted_discharge))),
            )
            replay_stored = np.asarray(
                [step.stored_energy_kwh for step in replay.steps], dtype=float
            )
            state_error = float(np.max(np.abs(battery_soc - replay_stored)))
            next_derating = _conservative_derating(replay, battery_spec)
            next_capacity = np.asarray(
                [step.available_capacity_kwh for step in replay.steps], dtype=float
            )
            next_fade = np.asarray(
                [
                    step.capacity_fade_kwh
                    / (step.available_capacity_kwh + step.capacity_fade_kwh)
                    if step.capacity_fade_kwh > 0 else 0.0
                    for step in replay.steps
                ],
                dtype=float,
            )
            profile_error = max(
                float(np.max(np.abs(next_derating - derating))),
                float(np.max(np.abs(next_capacity - available_capacity))),
                float(np.max(np.abs(next_fade - fade_fraction)))
                * battery.capacity_kwh,
            )
            if (
                requested_error <= tolerance
                and state_error <= tolerance
                and profile_error <= tolerance
            ):
                final = (
                    pv_used, grid_import, grid_export_kw, electric_load_result, hp_electric,
                    heat_delivered, max_heat_residual, battery_charge_kw,
                    battery_discharge_kw, battery_soc, water_tank_replay,
                    heater_power, heater_heat, dc_pv_used,
                )
                final_replay = replay
                iterations = iteration
                break

            # Successive LP/lifecycle coupling: the next solve uses the most
            # recent physical replay as its time-varying constraint profile.
            derating = next_derating
            available_capacity = next_capacity
            fade_fraction = next_fade
            iterations = iteration
        else:
            # Battery-free dispatch uses the same result contract without a
            # lifecycle replay or battery state variables.
            final = (
                pv_used, grid_import, grid_export_kw, electric_load_result, hp_electric,
                heat_delivered, max_heat_residual, None, None, None,
                water_tank_replay, heater_power, heater_heat, dc_pv_used,
            )
            iterations = iteration

    if final is None:
        raise RuntimeError("Dispatch optimization did not produce a feasible solution")

    (
        pv_used, grid_import, grid_export_kw, electric_load_result, hp_electric,
        heat_delivered, max_heat_residual, battery_charge_kw,
        battery_discharge_kw, battery_soc, water_tank_replay,
        heater_power, heater_heat, dc_pv_used,
    ) = final
    electric_residual = (
        pv_used + wind_used + dc_pv_to_ac_kw + grid_import
        + (battery_discharge_kw if battery_discharge_kw is not None else 0.0)
        - electric_load_result - hp_electric
        - (battery_charge_kw if battery_charge_kw is not None else 0.0)
        - (ev_charge_kw if ev_charge_kw is not None else 0.0)
        - grid_export_kw
        - sum(heater_power[:, i] for i, heater in enumerate(heater_specs) if heater.supply_type == "AC_GRID")
    )
    max_electric_residual = float(np.max(np.abs(electric_residual)))
    if max_electric_residual > 1e-7 or max_heat_residual > 1e-7:
        raise RuntimeError("Optimized dispatch violates an energy-bus balance")
    ev_balance_residual = np.zeros(n, dtype=float)
    if ev_spec is not None and ev_charge_kw is not None and ev_stored_energy_kwh is not None:
        previous_ev_energy = np.concatenate((
            [ev_spec.capacity_kwh * ev_spec.initial_soc],
            ev_stored_energy_kwh[:-1],
        ))
        ev_balance_residual = (
            ev_stored_energy_kwh
            - previous_ev_energy
            - ev_charge_kw * ev_spec.charge_efficiency
        )
        if np.max(np.abs(ev_balance_residual)) > 1e-7:
            raise RuntimeError("EV energy-state replay does not close")
        if np.any(
            ev_charge_kw
            > ev_spec.max_charge_kw * ev_data["availability_fraction"] + 1e-7
        ):
            raise RuntimeError("EV charging exceeds connection or charger limits")
        ev_soc_values = ev_stored_energy_kwh / ev_spec.capacity_kwh
        if (
            np.min(ev_soc_values) < ev_spec.minimum_soc - 1e-7
            or np.max(ev_soc_values) > ev_spec.maximum_soc + 1e-7
        ):
            raise RuntimeError("EV SOC is outside configured limits")
        for requirement in ev_spec.departure_requirements:
            if ev_soc_values[requirement.interval_index] < requirement.minimum_soc - 1e-7:
                raise RuntimeError("EV departure SOC requirement is not met")

    if np.max(grid_import) > float(data["grid_limit"]) + 1e-7:
        raise RuntimeError("Optimized dispatch violates the grid import limit")
    if np.max(grid_export_kw) > float(data["grid_export_limit"]) + 1e-7:
        raise RuntimeError("Optimized dispatch violates the grid export limit")
    if np.any((grid_import > 1e-7) & (grid_export_kw > 1e-7)):
        raise RuntimeError("Optimized dispatch imports and exports in the same interval")
    if dc_pv_source is not None:
        dc_heater_power = sum(heater_power[:, i] for i, heater in enumerate(heater_specs) if heater.supply_type == "DC_PV")
        dc_bus_residual = (
            dc_pv_available - dc_heater_power - dc_pv_to_ac_input_kw
            - np.maximum(dc_pv_available - dc_pv_used, 0.0)
        )
        if np.max(np.abs(dc_bus_residual)) > 1e-7:
            raise RuntimeError("DC PV bus energy balance does not close")

    objective = float(results.solver.objective)
    if not isfinite(objective):
        raise RuntimeError("Solver returned a non-finite objective")

    if final_replay is None:
        battery_result = {}
    else:
        battery_result = {
            "battery_charge_kw": np.asarray(
                [step.charge_ac_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_discharge_kw": np.asarray(
                [step.discharge_ac_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_soc": np.asarray(
                [step.soc for step in final_replay.steps], dtype=float
            ),
            "battery_stored_energy_kwh": np.asarray(
                [step.stored_energy_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_available_capacity_kwh": np.asarray(
                [step.available_capacity_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_state_of_health": np.asarray(
                [
                    step.available_capacity_kwh / battery_spec.battery.capacity_kwh
                    for step in final_replay.steps
                ],
                dtype=float,
            ),
            "battery_temperature_c": np.asarray(
                [step.temperature_c for step in final_replay.steps], dtype=float
            ),
            "battery_power_derating_fraction": np.asarray(
                [step.power_derating_fraction for step in final_replay.steps],
                dtype=float,
            ),
            "battery_capacity_fade_kwh": np.asarray(
                [step.capacity_fade_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_conversion_loss_kwh": np.asarray(
                [step.conversion_loss_kwh for step in final_replay.steps], dtype=float
            ),
            "battery_efc_increment": np.asarray(
                [step.equivalent_full_cycles_increment for step in final_replay.steps],
                dtype=float,
            ),
            "battery_max_abs_energy_balance_residual_kwh":
                final_replay.max_abs_energy_balance_residual_kwh,
            "battery_max_abs_thermal_balance_residual_kwh":
                final_replay.max_abs_thermal_balance_residual_kwh,
            "battery_optimization_iterations": iterations,
        }
    if water_tank_replay is None:
        water_tank_result = {}
    else:
        water_tank_result = {
            "water_tank_charge_kw_th": water_tank_replay.charge_power_kw_th,
            "water_tank_discharge_kw_th": water_tank_replay.discharge_power_kw_th,
            "water_tank_node_temperatures_c": water_tank_replay.node_temperatures_c,
            "water_tank_stored_energy_kwh_th": water_tank_replay.stored_energy_kwh_th,
            "water_tank_standing_loss_kwh_th": water_tank_replay.standing_loss_kwh_th,
            "water_tank_max_abs_energy_balance_residual_kwh_th":
                water_tank_replay.simulation.max_abs_balance_residual_kwh_th,
            "water_tank_max_abs_temperature_error_c":
                water_tank_replay.max_abs_temperature_error_c,
        }
    return DispatchResult(
        timestamps=timestamps,
        pv_used_kw=pv_used,
        wind_used_kw=wind_used,
        grid_import_kw=grid_import,
        grid_export_kw=grid_export_kw,
        pv_curtailment_kw=np.maximum(pv_available - pv_used, 0.0),
        wind_curtailment_kw=np.maximum(wind_available - wind_used, 0.0),
        electric_demand_kw=electric_load_result,
        heat_pump_electric_kw=hp_electric,
        heat_delivered_kw=heat_delivered,
        objective_cost=objective,
        max_electric_balance_residual_kw=max_electric_residual,
        max_heat_balance_residual_kw=max_heat_residual,
        **battery_result,
        **water_tank_result,
        electric_heater_power_kw=heater_power if heater_components else None,
        electric_heater_heat_kw_th=heater_heat if heater_components else None,
        electric_heater_names=tuple(h.name for h in heater_specs),
        dc_pv_used_kw=dc_pv_used if dc_pv_source is not None else None,
        dc_pv_to_ac_kw=dc_pv_to_ac_kw if dc_pv_inverter is not None else None,
        dc_pv_curtailment_kw=(
            np.maximum(dc_pv_available - dc_pv_used, 0.0)
            if dc_pv_source is not None else None
        ),
        ev_charge_kw=ev_charge_kw,
        ev_stored_energy_kwh=ev_stored_energy_kwh,
        ev_soc=(ev_stored_energy_kwh / ev_spec.capacity_kwh if ev_stored_energy_kwh is not None else None),
        ev_max_abs_energy_balance_residual_kwh=float(np.max(np.abs(ev_balance_residual))),
    )
