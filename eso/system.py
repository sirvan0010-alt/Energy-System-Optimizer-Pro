"""Integrated chronological dispatch, sizing search and automation concept."""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import product
from math import isfinite

from .storage import BatterySpec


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

    def validate(self):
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
        if (
            not isfinite(self.electric_heater_efficiency)
            or not 0 < self.electric_heater_efficiency <= 1
        ):
            raise ValueError("electric_heater_efficiency must be finite and in (0, 1]")
        if self.grid_import_limit_kw is not None and (
            not isfinite(self.grid_import_limit_kw) or self.grid_import_limit_kw < 0
        ):
            raise ValueError("grid_import_limit_kw must be finite and >= 0")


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


@dataclass(frozen=True)
class HybridSimulation:
    hours: tuple[HybridHour, ...]
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
    renewable_used_kwh: float
    renewable_curtailed_kwh: float


def simulate_hybrid(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float],
                    heat_load_kwh_th: Sequence[float], spec: HybridSystemSpec, *,
                    timestep_hours: float = 1.0,
                    grid_available: Sequence[bool] | None = None) -> HybridSimulation:
    """PV-first dispatch with electrical battery and separate sand/water heat stores."""
    spec.validate()
    n = len(pv_kwh)
    if len(electric_load_kwh) != n or len(heat_load_kwh_th) != n or timestep_hours <= 0:
        raise ValueError("Series lengths must match and timestep must be positive")
    if grid_available is None:
        grid_available = [spec.grid_available] * n
    if len(grid_available) != n:
        raise ValueError("grid_available must match the time series length")

    b = spec.battery
    battery = b.capacity_kwh * b.initial_soc
    battery_min = b.capacity_kwh * b.min_soc
    battery_max = b.capacity_kwh * b.max_soc
    sand = water = 0.0
    rows = []
    total_import = total_export = unmet_e = unmet_h = used = curtailed = 0.0

    for i, (pv0, load0, heat0, grid) in enumerate(zip(
            pv_kwh, electric_load_kwh, heat_load_kwh_th, grid_available)):
        pv, load, heat = float(pv0), float(load0), float(heat0)
        if not all(isfinite(value) and value >= 0 for value in (pv, load, heat)):
            raise ValueError(f"Inputs must be finite and >= 0 at timestep {i}")
        surplus = max(0.0, pv - load)
        deficit = max(0.0, load - pv)

        batt_charge = min(surplus, b.max_charge_kw * timestep_hours,
                           max(0.0, battery_max - battery) / b.charge_efficiency)
        battery += batt_charge * b.charge_efficiency
        surplus -= batt_charge
        batt_discharge = min(deficit, b.max_discharge_kw * timestep_hours,
                              max(0.0, battery - battery_min) * b.discharge_efficiency)
        battery -= batt_discharge / b.discharge_efficiency
        deficit -= batt_discharge

        sand *= (1 - spec.sand_loss_fraction_per_day) ** (timestep_hours / 24)
        water *= (1 - spec.water_loss_fraction_per_day) ** (timestep_hours / 24)
        sand_heat = min(heat, spec.sand_discharge_kw_th * timestep_hours, sand)
        sand -= sand_heat
        heat_left = heat - sand_heat
        water_heat = min(heat_left, spec.water_discharge_kw_th * timestep_hours, water)
        water -= water_heat
        heat_left -= water_heat

        # Surplus PV first charges the water tank, then the sand store.
        water_electric = min(surplus, spec.water_charge_kw_th * timestep_hours /
                             spec.electric_heater_efficiency,
                             max(0.0, spec.water_capacity_kwh_th - water) /
                             spec.electric_heater_efficiency)
        water_charge = water_electric * spec.electric_heater_efficiency
        water += water_charge
        surplus -= water_electric

        sand_electric = min(surplus, spec.sand_charge_kw_th * timestep_hours /
                            spec.electric_heater_efficiency,
                            max(0.0, spec.sand_capacity_kwh_th - sand) /
                            spec.electric_heater_efficiency)
        sand_charge = sand_electric * spec.electric_heater_efficiency
        sand += sand_charge
        surplus -= sand_electric

        # Current-step charging may serve current-step heat demand, bounded by exchanger power.
        water_extra = min(heat_left, spec.water_discharge_kw_th * timestep_hours, water_charge)
        water -= water_extra
        heat_left -= water_extra
        sand_extra = min(heat_left, spec.sand_discharge_kw_th * timestep_hours, sand_charge)
        sand -= sand_extra
        heat_left -= sand_extra
        water_delivered = water_heat + water_extra
        sand_delivered = sand_heat + sand_extra
        heat_unmet = max(0.0, heat_left)

        if grid:
            grid_import = deficit if spec.grid_import_limit_kw is None else min(
                deficit, spec.grid_import_limit_kw * timestep_hours)
            unserved = max(0.0, deficit - grid_import)
            grid_export = surplus
        else:
            grid_import = 0.0
            unserved = deficit
            grid_export = 0.0
            curtailed += surplus
        total_import += grid_import
        total_export += grid_export
        unmet_e += unserved
        unmet_h += heat_unmet
        used += min(pv, load) + batt_discharge + water_electric + sand_electric
        rows.append(HybridHour(
            pv, load, heat, battery / b.capacity_kwh, batt_charge, batt_discharge,
            sand / spec.sand_capacity_kwh_th if spec.sand_capacity_kwh_th else 0.0,
            sand_charge, sand_delivered,
            water / spec.water_capacity_kwh_th if spec.water_capacity_kwh_th else 0.0,
            water_charge, water_delivered, grid_import, grid_export, unserved, heat_unmet))

    return HybridSimulation(tuple(rows), total_import, total_export, unmet_e, unmet_h,
                            used, curtailed)


@dataclass(frozen=True)
class CostAssumptions:
    battery_eur_per_kwh: float = 350.0
    sand_eur_per_kwh_th: float = 40.0
    water_tank_eur_per_kwh_th: float = 80.0
    unmet_electricity_penalty_eur_per_kwh: float = 1000.0
    unmet_heat_penalty_eur_per_kwh: float = 250.0


def optimize_storage_sizes(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float],
    heat_load_kwh_th: Sequence[float], *, battery_capacities_kwh: Sequence[float],
    sand_capacities_kwh_th: Sequence[float], water_capacities_kwh_th: Sequence[float],
    battery_power_ratio: float = 0.5, costs: CostAssumptions = CostAssumptions()):
    """Finite grid search over electrical battery, sand and hot-water capacities."""
    ranked = []
    for batt, sand, water in product(battery_capacities_kwh, sand_capacities_kwh_th,
                                     water_capacities_kwh_th):
        if batt <= 0:
            continue
        battery = BatterySpec(batt, batt * battery_power_ratio,
                              batt * battery_power_ratio, initial_soc=0.5)
        spec = HybridSystemSpec(battery, sand, sand, sand, water_capacity_kwh_th=water,
                                water_charge_kw_th=water, water_discharge_kw_th=water)
        sim = simulate_hybrid(pv_kwh, electric_load_kwh, heat_load_kwh_th, spec)
        capex = (batt * costs.battery_eur_per_kwh + sand * costs.sand_eur_per_kwh_th
                 + water * costs.water_tank_eur_per_kwh_th)
        score = (capex + sim.unmet_electricity_kwh * costs.unmet_electricity_penalty_eur_per_kwh
                 + sim.unmet_heat_kwh_th * costs.unmet_heat_penalty_eur_per_kwh)
        ranked.append({"battery_kwh": batt, "sand_kwh_th": sand, "water_kwh_th": water,
            "estimated_capex_eur": capex, "unmet_electricity_kwh": sim.unmet_electricity_kwh,
            "unmet_heat_kwh_th": sim.unmet_heat_kwh_th, "objective_score_eur": score})
    return sorted(ranked, key=lambda x: x["objective_score_eur"])


def automation_concept():
    return {
        "controller_options": ["Home Assistant", "Loxone", "Siemens LOGO!/S7", "Modbus/MQTT EMS"],
        "inputs": ["PV_power_kW", "house_load_kW", "battery_SOC_pct", "grid_available",
                   "sand_temperature_C", "water_tank_temperature_C", "heat_demand_kW_th",
                   "EV_charge_request_kW"],
        "outputs": ["battery_charge_limit_kW", "battery_discharge_limit_kW",
                    "sand_heater_power_limit_kW", "water_heater_power_setpoint_kW",
                    "EV_charge_limit_kW", "noncritical_load_shed_request"],
        "interlocks": ["Certified BMS protection remains autonomous",
                       "Independent thermal overtemperature cut-outs remain hardwired",
                       "Legionella hygiene cycle and anti-scald protection must be independently validated",
                       "Grid anti-islanding and electrical protection remain certified"],
        "fallback": "On communications loss, each device returns to manufacturer-approved local safe mode.",
    }
