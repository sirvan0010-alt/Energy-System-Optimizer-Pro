"""Chronological electrical and thermal dispatch with explicit bus balances.

The dispatcher is a transparent screening model. It is not a certified plant
controller or a substitute for equipment-specific performance maps.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from itertools import product
from math import isfinite

from .contracts import energy_balance_residual_kwh
from .storage import BatterySpec
from .thermal import (
    ElectricBoilerSpec,
    HeatPumpSpec,
    LpgBoilerSpec,
    electric_boiler_production,
    heat_pump_production,
    lpg_boiler_production,
)


@dataclass(frozen=True)
class HybridSystemSpec:
    battery: BatterySpec
    sand_capacity_kwh_th: float = 0.0
    sand_charge_kw_th: float = 0.0
    sand_discharge_kw_th: float = 0.0
    sand_loss_fraction_per_day: float = 0.01
    water_capacity_kwh_th: float = 0.0
    water_charge_kw_th: float = 0.0
    water_discharge_kw_th: float = 0.0
    water_loss_fraction_per_day: float = 0.01
    electric_heater_efficiency: float = 0.98
    grid_available: bool = True
    grid_import_limit_kw: float | None = None
    heat_pump: HeatPumpSpec | None = None
    electric_boiler: ElectricBoilerSpec | None = None
    lpg_boiler: LpgBoilerSpec | None = None
    thermal_source_order: tuple[str, ...] = (
        "heat_pump", "electric_boiler", "lpg_boiler",
    )

    def validate(self) -> None:
        self.battery.validate()
        nonnegative = (
            "sand_capacity_kwh_th", "sand_charge_kw_th", "sand_discharge_kw_th",
            "water_capacity_kwh_th", "water_charge_kw_th", "water_discharge_kw_th",
        )
        for name in nonnegative:
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        for name in ("sand_loss_fraction_per_day", "water_loss_fraction_per_day"):
            value = getattr(self, name)
            if not isfinite(value) or not 0 <= value < 1:
                raise ValueError(f"{name} must be finite and in [0, 1)")
        if not isfinite(self.electric_heater_efficiency) or not (
            0 < self.electric_heater_efficiency <= 1
        ):
            raise ValueError("electric_heater_efficiency must be finite and in (0, 1]")
        if self.grid_import_limit_kw is not None and (
            not isfinite(self.grid_import_limit_kw) or self.grid_import_limit_kw < 0
        ):
            raise ValueError("grid_import_limit_kw must be finite and >= 0")
        if self.heat_pump is not None:
            self.heat_pump.validate()
        if self.electric_boiler is not None:
            self.electric_boiler.validate()
        if self.lpg_boiler is not None:
            self.lpg_boiler.validate()
        allowed = {"heat_pump", "electric_boiler", "lpg_boiler"}
        if len(set(self.thermal_source_order)) != len(self.thermal_source_order):
            raise ValueError("thermal_source_order must not contain duplicates")
        if any(source not in allowed for source in self.thermal_source_order):
            raise ValueError("thermal_source_order contains an unknown source")


@dataclass(frozen=True)
class HybridHour:
    pv_kwh: float
    electric_load_kwh: float
    heat_load_kwh_th: float
    battery_soc: float
    battery_charge_kwh: float
    battery_discharge_kwh: float
    sand_soc: float
    sand_charge_kwh_th: float
    sand_delivered_kwh_th: float
    water_soc: float
    water_charge_kwh_th: float
    water_delivered_kwh_th: float
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
    wind_kwh: float = 0.0
    electric_load_served_kwh: float = 0.0
    heat_pump_heat_kwh_th: float = 0.0
    heat_pump_electric_kwh_e: float = 0.0
    heat_pump_cop: float | None = None
    electric_boiler_heat_kwh_th: float = 0.0
    electric_boiler_electric_kwh_e: float = 0.0
    lpg_boiler_heat_kwh_th: float = 0.0
    lpg_fuel_kwh_lhv: float = 0.0
    heat_pump_ambient_heat_kwh_th: float = 0.0
    electric_boiler_conversion_loss_kwh: float = 0.0
    lpg_boiler_conversion_loss_kwh: float = 0.0
    battery_balance_residual_kwh: float = 0.0
    sand_balance_residual_kwh_th: float = 0.0
    water_balance_residual_kwh_th: float = 0.0
    electrical_bus_balance_residual_kwh: float = 0.0
    thermal_bus_balance_residual_kwh_th: float = 0.0
    renewable_curtailed_kwh: float = 0.0
    status: str = "OK"


@dataclass(frozen=True)
class HybridSimulation:
    hours: tuple[HybridHour, ...]
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
    renewable_used_kwh: float
    renewable_curtailed_kwh: float
    total_wind_kwh: float = 0.0
    total_heat_pump_electric_kwh: float = 0.0
    total_electric_boiler_electric_kwh: float = 0.0
    total_lpg_fuel_kwh_lhv: float = 0.0
    total_heat_pump_ambient_heat_kwh_th: float = 0.0
    total_electric_boiler_conversion_loss_kwh: float = 0.0
    total_lpg_boiler_conversion_loss_kwh: float = 0.0
    max_abs_electrical_bus_residual_kwh: float = 0.0
    max_abs_thermal_bus_residual_kwh_th: float = 0.0
    max_abs_battery_residual_kwh: float = 0.0
    max_abs_sand_residual_kwh_th: float = 0.0
    max_abs_water_residual_kwh_th: float = 0.0


def _draw_electricity(
    requested_kwh: float,
    renewable_remaining_kwh: float,
    battery_stored_kwh: float,
    battery_min_kwh: float,
    battery_max_discharge_kw: float,
    discharge_efficiency: float,
    timestep_hours: float,
    grid_remaining_kwh: float,
) -> tuple[float, float, float, float, float]:
    """Supply one electrical demand; renewable, battery, then grid."""
    renewable = min(requested_kwh, renewable_remaining_kwh)
    remaining = requested_kwh - renewable
    battery_output = min(
        remaining,
        battery_max_discharge_kw * timestep_hours,
        max(0.0, battery_stored_kwh - battery_min_kwh) * discharge_efficiency,
    )
    battery_after = battery_stored_kwh - battery_output / discharge_efficiency
    remaining -= battery_output
    grid = min(remaining, grid_remaining_kwh)
    remaining -= grid
    return renewable, battery_output, grid, max(0.0, remaining), battery_after


def simulate_hybrid(
    pv_kwh: Sequence[float],
    electric_load_kwh: Sequence[float],
    heat_load_kwh_th: Sequence[float],
    spec: HybridSystemSpec,
    *,
    timestep_hours: float = 1.0,
    grid_available: Sequence[bool] | None = None,
    wind_kwh: Sequence[float] | None = None,
    outdoor_temperature_c: Sequence[float] | None = None,
) -> HybridSimulation:
    """Simulate PV+wind, electrical loads, battery, grid and thermal plant.

    Per interval priority:
    1. Base electrical load from renewable generation, battery, then grid.
    2. Thermal stores discharge to meet heat demand.
    3. Enabled heat sources run in thermal_source_order. Heat pumps and
       electric boilers consume renewable/battery/grid electricity; LPG is
       independent of the electrical bus.
    4. Remaining renewable surplus may charge water then sand stores, followed
       by the electrical battery. Remaining surplus is exported or curtailed.

    Missing outdoor temperatures use a constant 7 C screening assumption when
    a heat pump is enabled. No grid charging of stores is performed.
    """
    spec.validate()
    n = len(pv_kwh)
    if len(electric_load_kwh) != n or len(heat_load_kwh_th) != n:
        raise ValueError("PV, electric-load and heat-load series must have equal lengths")
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if wind_kwh is None:
        wind_kwh = [0.0] * n
    if len(wind_kwh) != n:
        raise ValueError("wind_kwh must match the time-series length")
    if outdoor_temperature_c is None:
        outdoor_temperature_c = [7.0] * n
    if len(outdoor_temperature_c) != n:
        raise ValueError("outdoor_temperature_c must match the time-series length")
    if grid_available is None:
        grid_available = [spec.grid_available] * n
    if len(grid_available) != n:
        raise ValueError("grid_available must match the time-series length")

    battery_spec = spec.battery
    battery = battery_spec.capacity_kwh * battery_spec.initial_soc
    battery_min = battery_spec.capacity_kwh * battery_spec.min_soc
    battery_max = battery_spec.capacity_kwh * battery_spec.max_soc
    sand = 0.0
    water = 0.0
    rows: list[HybridHour] = []
    total_import = total_export = unmet_e = unmet_h = 0.0
    total_wind = total_hp_e = total_eb_e = total_lpg = 0.0
    total_hp_ambient = total_eb_loss = total_lpg_loss = 0.0
    curtailed_total = renewable_used_total = 0.0

    for i, (pv0, wind0, load0, heat0, outdoor, grid) in enumerate(zip(
        pv_kwh, wind_kwh, electric_load_kwh, heat_load_kwh_th,
        outdoor_temperature_c, grid_available,
    )):
        pv, wind, load, heat, outdoor = map(float, (pv0, wind0, load0, heat0, outdoor))
        if not all(isfinite(x) and x >= 0 for x in (pv, wind, load, heat)):
            raise ValueError(f"Energy inputs must be finite and >= 0 at timestep {i}")
        if not isfinite(outdoor):
            raise ValueError(f"outdoor_temperature_c[{i}] must be finite")

        battery_before = battery
        sand_before = sand
        water_before = water
        renewable_generation = pv + wind
        renewable_remaining = renewable_generation
        grid_remaining = (
            spec.grid_import_limit_kw * timestep_hours
            if grid and spec.grid_import_limit_kw is not None
            else (float("inf") if grid else 0.0)
        )
        grid_import = 0.0
        battery_discharge = 0.0
        battery_charge = 0.0
        unmet_electric = 0.0

        # Serve the non-heating electrical load first.
        ren, batt, grid_e, unmet_electric, battery = _draw_electricity(
            load, renewable_remaining, battery, battery_min,
            battery_spec.max_discharge_kw, battery_spec.discharge_efficiency,
            timestep_hours, grid_remaining,
        )
        renewable_remaining -= ren
        battery_discharge += batt
        grid_import += grid_e
        grid_remaining -= grid_e
        load_served = load - unmet_electric

        # Standing losses are applied before thermal discharge.
        sand_loss = min(
            sand,
            sand * (1 - (1 - spec.sand_loss_fraction_per_day) ** (timestep_hours / 24)),
        )
        water_loss = min(
            water,
            water * (1 - (1 - spec.water_loss_fraction_per_day) ** (timestep_hours / 24)),
        )
        sand -= sand_loss
        water -= water_loss

        sand_delivered = min(heat, spec.sand_discharge_kw_th * timestep_hours, sand)
        sand -= sand_delivered
        heat_remaining = heat - sand_delivered
        water_delivered = min(
            heat_remaining, spec.water_discharge_kw_th * timestep_hours, water
        )
        water -= water_delivered
        heat_remaining -= water_delivered

        hp_heat = hp_electric = hp_ambient = 0.0
        hp_cop = None
        eb_heat = eb_electric = eb_loss = 0.0
        lpg_heat = lpg_fuel = lpg_loss = 0.0
        status = "OK"

        def draw_heat_electricity(electric_kwh: float) -> None:
            nonlocal renewable_remaining, battery, battery_discharge, grid_import
            nonlocal grid_remaining
            ren_h, batt_h, grid_h, unmet_h_e, battery_after = _draw_electricity(
                electric_kwh, renewable_remaining, battery, battery_min,
                battery_spec.max_discharge_kw, battery_spec.discharge_efficiency,
                timestep_hours, grid_remaining,
            )
            if unmet_h_e > 1e-9:
                raise RuntimeError("Internal dispatch error: thermal source was over-allocated electricity")
            renewable_remaining -= ren_h
            battery_discharge += batt_h
            grid_import += grid_h
            grid_remaining -= grid_h
            battery = battery_after

        for source in spec.thermal_source_order:
            if heat_remaining <= 1e-12:
                break
            if source == "heat_pump" and spec.heat_pump is not None:
                hp_cop, cop_clamped = spec.heat_pump.cop_at(outdoor)
                battery_available = min(
                    battery_spec.max_discharge_kw * timestep_hours,
                    max(0.0, battery - battery_min) * battery_spec.discharge_efficiency,
                )
                max_heat_from_electricity = (
                    renewable_remaining + battery_available + grid_remaining
                ) * hp_cop
                hp_request = min(
                    heat_remaining,
                    spec.heat_pump.rated_capacity_kw_th * timestep_hours,
                    max_heat_from_electricity,
                )
                production = heat_pump_production(
                    spec.heat_pump, hp_request, timestep_hours, outdoor
                )
                hp_heat += production.useful_heat_kwh_th
                hp_electric += production.electric_input_kwh_e
                hp_ambient += production.ambient_heat_kwh_th
                draw_heat_electricity(production.electric_input_kwh_e)
                heat_remaining -= production.useful_heat_kwh_th
                if cop_clamped:
                    status = "CLAMPED"
            elif source == "electric_boiler" and spec.electric_boiler is not None:
                efficiency = spec.electric_boiler.efficiency
                battery_available = min(
                    battery_spec.max_discharge_kw * timestep_hours,
                    max(0.0, battery - battery_min) * battery_spec.discharge_efficiency,
                )
                max_heat_from_electricity = (
                    renewable_remaining + battery_available + grid_remaining
                ) * efficiency
                eb_request = min(
                    heat_remaining,
                    spec.electric_boiler.rated_capacity_kw_th * timestep_hours,
                    max_heat_from_electricity,
                )
                production = electric_boiler_production(
                    spec.electric_boiler, eb_request, timestep_hours
                )
                eb_heat += production.useful_heat_kwh_th
                eb_electric += production.electric_input_kwh_e
                eb_loss += production.conversion_loss_kwh
                draw_heat_electricity(production.electric_input_kwh_e)
                heat_remaining -= production.useful_heat_kwh_th
            elif source == "lpg_boiler" and spec.lpg_boiler is not None:
                production = lpg_boiler_production(
                    spec.lpg_boiler, heat_remaining, timestep_hours
                )
                lpg_heat += production.useful_heat_kwh_th
                lpg_fuel += production.fuel_input_kwh_lhv
                lpg_loss += production.conversion_loss_kwh
                heat_remaining -= production.useful_heat_kwh_th

        unmet_heat = max(0.0, heat_remaining)
        heat_served = heat - unmet_heat

        # Renewable surplus can charge thermal stores through resistance heaters.
        water_charge = sand_charge = 0.0
        water_heater_e = sand_heater_e = 0.0
        if renewable_remaining > 0 and spec.water_capacity_kwh_th > water:
            water_heater_e = min(
                renewable_remaining,
                spec.water_charge_kw_th * timestep_hours / spec.electric_heater_efficiency,
                (spec.water_capacity_kwh_th - water) / spec.electric_heater_efficiency,
            )
            water_charge = water_heater_e * spec.electric_heater_efficiency
            water += water_charge
            renewable_remaining -= water_heater_e
        if renewable_remaining > 0 and spec.sand_capacity_kwh_th > sand:
            sand_heater_e = min(
                renewable_remaining,
                spec.sand_charge_kw_th * timestep_hours / spec.electric_heater_efficiency,
                (spec.sand_capacity_kwh_th - sand) / spec.electric_heater_efficiency,
            )
            sand_charge = sand_heater_e * spec.electric_heater_efficiency
            sand += sand_charge
            renewable_remaining -= sand_heater_e

        # Remaining renewable surplus charges the electrical battery.
        if renewable_remaining > 0:
            battery_charge = min(
                renewable_remaining,
                battery_spec.max_charge_kw * timestep_hours,
                max(0.0, battery_max - battery) / battery_spec.charge_efficiency,
            )
            battery += battery_charge * battery_spec.charge_efficiency
            renewable_remaining -= battery_charge

        grid_export = 0.0
        curtailed = 0.0
        if grid:
            grid_export = renewable_remaining
        else:
            curtailed = renewable_remaining

        battery_losses = (
            battery_charge * (1 - battery_spec.charge_efficiency)
            + battery_discharge * (1 / battery_spec.discharge_efficiency - 1)
        )
        battery_residual = energy_balance_residual_kwh(
            battery_charge, battery_discharge, battery - battery_before, battery_losses
        )
        sand_residual = energy_balance_residual_kwh(
            sand_charge, sand_delivered, sand - sand_before, sand_loss
        )
        water_residual = energy_balance_residual_kwh(
            water_charge, water_delivered, water - water_before, water_loss
        )
        electrical_residual = (
            renewable_generation + grid_import + battery_discharge
            - load_served - hp_electric - eb_electric - water_heater_e
            - sand_heater_e - battery_charge - grid_export - curtailed
        )
        thermal_residual = (
            hp_heat + eb_heat + lpg_heat + sand_delivered + water_delivered - heat_served
        )
        renewable_used = renewable_generation - grid_export - curtailed
        renewable_used_total += renewable_used
        curtailed_total += curtailed
        total_import += grid_import
        total_export += grid_export
        unmet_e += unmet_electric
        unmet_h += unmet_heat
        total_wind += wind
        total_hp_e += hp_electric
        total_eb_e += eb_electric
        total_lpg += lpg_fuel
        total_hp_ambient += hp_ambient
        total_eb_loss += eb_loss
        total_lpg_loss += lpg_loss

        rows.append(HybridHour(
            pv_kwh=pv,
            electric_load_kwh=load,
            heat_load_kwh_th=heat,
            battery_soc=battery / battery_spec.capacity_kwh,
            battery_charge_kwh=battery_charge,
            battery_discharge_kwh=battery_discharge,
            sand_soc=sand / spec.sand_capacity_kwh_th if spec.sand_capacity_kwh_th else 0.0,
            sand_charge_kwh_th=sand_charge,
            sand_delivered_kwh_th=sand_delivered,
            water_soc=water / spec.water_capacity_kwh_th if spec.water_capacity_kwh_th else 0.0,
            water_charge_kwh_th=water_charge,
            water_delivered_kwh_th=water_delivered,
            grid_import_kwh=grid_import,
            grid_export_kwh=grid_export,
            unmet_electricity_kwh=unmet_electric,
            unmet_heat_kwh_th=unmet_heat,
            wind_kwh=wind,
            electric_load_served_kwh=load_served,
            heat_pump_heat_kwh_th=hp_heat,
            heat_pump_electric_kwh_e=hp_electric,
            heat_pump_cop=hp_cop,
            electric_boiler_heat_kwh_th=eb_heat,
            electric_boiler_electric_kwh_e=eb_electric,
            lpg_boiler_heat_kwh_th=lpg_heat,
            lpg_fuel_kwh_lhv=lpg_fuel,
            heat_pump_ambient_heat_kwh_th=hp_ambient,
            electric_boiler_conversion_loss_kwh=eb_loss,
            lpg_boiler_conversion_loss_kwh=lpg_loss,
            battery_balance_residual_kwh=battery_residual,
            sand_balance_residual_kwh_th=sand_residual,
            water_balance_residual_kwh_th=water_residual,
            electrical_bus_balance_residual_kwh=electrical_residual,
            thermal_bus_balance_residual_kwh_th=thermal_residual,
            renewable_curtailed_kwh=curtailed,
            status=status,
        ))

    return HybridSimulation(
        hours=tuple(rows),
        grid_import_kwh=total_import,
        grid_export_kwh=total_export,
        unmet_electricity_kwh=unmet_e,
        unmet_heat_kwh_th=unmet_h,
        renewable_used_kwh=renewable_used_total,
        renewable_curtailed_kwh=curtailed_total,
        total_wind_kwh=total_wind,
        total_heat_pump_electric_kwh=total_hp_e,
        total_electric_boiler_electric_kwh=total_eb_e,
        total_lpg_fuel_kwh_lhv=total_lpg,
        total_heat_pump_ambient_heat_kwh_th=total_hp_ambient,
        total_electric_boiler_conversion_loss_kwh=total_eb_loss,
        total_lpg_boiler_conversion_loss_kwh=total_lpg_loss,
        max_abs_electrical_bus_residual_kwh=max(
            (abs(x.electrical_bus_balance_residual_kwh) for x in rows), default=0.0
        ),
        max_abs_thermal_bus_residual_kwh_th=max(
            (abs(x.thermal_bus_balance_residual_kwh_th) for x in rows), default=0.0
        ),
        max_abs_battery_residual_kwh=max(
            (abs(x.battery_balance_residual_kwh) for x in rows), default=0.0
        ),
        max_abs_sand_residual_kwh_th=max(
            (abs(x.sand_balance_residual_kwh_th) for x in rows), default=0.0
        ),
        max_abs_water_residual_kwh_th=max(
            (abs(x.water_balance_residual_kwh_th) for x in rows), default=0.0
        ),
    )


@dataclass(frozen=True)
class CostAssumptions:
    battery_eur_per_kwh: float = 350.0
    sand_eur_per_kwh_th: float = 40.0
    water_tank_eur_per_kwh_th: float = 80.0
    unmet_electricity_penalty_eur_per_kwh: float = 1000.0
    unmet_heat_penalty_eur_per_kwh: float = 250.0


def optimize_storage_sizes(
    pv_kwh: Sequence[float],
    electric_load_kwh: Sequence[float],
    heat_load_kwh_th: Sequence[float],
    *,
    battery_capacities_kwh: Sequence[float],
    sand_capacities_kwh_th: Sequence[float],
    water_capacities_kwh_th: Sequence[float],
    battery_power_ratio: float = 0.5,
    costs: CostAssumptions = CostAssumptions(),
    system_template: HybridSystemSpec | None = None,
    outdoor_temperature_c: Sequence[float] | None = None,
    grid_available: Sequence[bool] | None = None,
    timestep_hours: float = 1.0,
):
    """Finite grid search over storage sizes using an optional thermal plant template.

    When a system template is supplied, its heat sources, grid limits, dispatch
    order, efficiencies and storage power limits are preserved while candidate
    storage capacities and battery size are substituted. This prevents the
    optimizer from treating all heat demand as unmet merely because no heat
    source was configured in its default screening setup.
    """
    ranked = []
    for batt, sand, water in product(
        battery_capacities_kwh, sand_capacities_kwh_th, water_capacities_kwh_th
    ):
        if batt <= 0:
            continue
        battery = BatterySpec(
            batt, batt * battery_power_ratio, batt * battery_power_ratio, initial_soc=0.5
        )
        if system_template is None:
            spec = HybridSystemSpec(
                battery, sand, sand, sand,
                water_capacity_kwh_th=water,
                water_charge_kw_th=water,
                water_discharge_kw_th=water,
            )
        else:
            spec = replace(
                system_template,
                battery=battery,
                sand_capacity_kwh_th=sand,
                water_capacity_kwh_th=water,
            )
        sim = simulate_hybrid(
            pv_kwh,
            electric_load_kwh,
            heat_load_kwh_th,
            spec,
            timestep_hours=timestep_hours,
            grid_available=grid_available,
            outdoor_temperature_c=outdoor_temperature_c,
        )
        capex = (
            batt * costs.battery_eur_per_kwh
            + sand * costs.sand_eur_per_kwh_th
            + water * costs.water_tank_eur_per_kwh_th
        )
        score = (
            capex
            + sim.unmet_electricity_kwh * costs.unmet_electricity_penalty_eur_per_kwh
            + sim.unmet_heat_kwh_th * costs.unmet_heat_penalty_eur_per_kwh
        )
        ranked.append({
            "battery_kwh": batt,
            "sand_kwh_th": sand,
            "water_kwh_th": water,
            "estimated_capex_eur": capex,
            "unmet_electricity_kwh": sim.unmet_electricity_kwh,
            "unmet_heat_kwh_th": sim.unmet_heat_kwh_th,
            "grid_import_kwh": sim.grid_import_kwh,
            "grid_export_kwh": sim.grid_export_kwh,
            "max_abs_electrical_bus_residual_kwh": sim.max_abs_electrical_bus_residual_kwh,
            "max_abs_thermal_bus_residual_kwh_th": sim.max_abs_thermal_bus_residual_kwh_th,
            "objective_score_eur": score,
        })
    return sorted(ranked, key=lambda x: x["objective_score_eur"])


def automation_concept():
    return {
        "controller_options": ["Home Assistant", "Loxone", "Siemens LOGO!/S7", "Modbus/MQTT EMS"],
        "inputs": [
            "PV_power_kW", "wind_power_kW", "house_load_kW", "battery_SOC_pct",
            "grid_available", "sand_temperature_C", "water_tank_temperature_C",
            "heat_demand_kW_th", "outdoor_temperature_C", "EV_charge_request_kW",
        ],
        "outputs": [
            "battery_charge_limit_kW", "battery_discharge_limit_kW",
            "sand_heater_power_limit_kW", "water_heater_power_setpoint_kW",
            "heat_pump_power_request_kW", "electric_boiler_power_request_kW",
            "lpg_boiler_enable", "EV_charge_limit_kW", "noncritical_load_shed_request",
        ],
        "interlocks": [
            "Certified BMS protection remains autonomous",
            "Independent thermal overtemperature cut-outs remain hardwired",
            "Legionella hygiene cycle and anti-scald protection must be independently validated",
            "Grid anti-islanding and electrical protection remain certified",
            "Fuel shutoff, combustion-air and flue safety remain independent of EMS",
        ],
        "fallback": (
            "On communications loss, each device returns to manufacturer-approved local safe mode."
        ),
    }
