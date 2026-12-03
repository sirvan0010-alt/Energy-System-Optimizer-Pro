"""Technology-aware storage sizing and deterministic hourly dispatch models.

All electrical energies are kWh_e, thermal energies are kWh_th, and power
ratings are kW_e or kW_th as indicated. Models are transparent engineering
approximations; they are not substitutes for certified product data.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Sequence


def _positive(name: str, value: float, *, allow_zero: bool = False) -> None:
    if not isfinite(value) or (value < 0 if allow_zero else value <= 0):
        op = ">= 0" if allow_zero else "> 0"
        raise ValueError(f"{name} must be {op}")


@dataclass(frozen=True)
class BatterySpec:
    """Electrical battery model; chemistry-specific values are user supplied."""

    capacity_kwh: float
    max_charge_kw: float
    max_discharge_kw: float
    charge_efficiency: float = 0.96
    discharge_efficiency: float = 0.96
    min_soc: float = 0.10
    max_soc: float = 0.95
    initial_soc: float = 0.50
    chemistry: str = "unspecified"

    def validate(self) -> None:
        _positive("capacity_kwh", self.capacity_kwh)
        _positive("max_charge_kw", self.max_charge_kw, allow_zero=True)
        _positive("max_discharge_kw", self.max_discharge_kw, allow_zero=True)
        for name in ("charge_efficiency", "discharge_efficiency"):
            value = getattr(self, name)
            if not 0 < value <= 1:
                raise ValueError(f"{name} must be in (0, 1]")
        if not 0 <= self.min_soc < self.max_soc <= 1:
            raise ValueError("SOC limits must satisfy 0 <= min_soc < max_soc <= 1")
        if not self.min_soc <= self.initial_soc <= self.max_soc:
            raise ValueError("initial_soc must be within SOC limits")


@dataclass(frozen=True)
class BatterySizing:
    nominal_capacity_kwh: float
    usable_capacity_kwh: float
    required_discharge_power_kw: float


def size_battery(
    required_load_kwh: float,
    autonomy_hours: float,
    peak_load_kw: float,
    spec: BatterySpec,
) -> BatterySizing:
    """Size nominal capacity for a constant average load over an autonomy window.

    required_load_kwh is the total AC-side energy required during the window.
    The estimate includes discharge efficiency and the configured usable SOC
    window. It does not include temperature derating, ageing reserve or inverter
    standby losses; add those explicitly in a project-specific design.
    """
    spec.validate()
    _positive("required_load_kwh", required_load_kwh, allow_zero=True)
    _positive("autonomy_hours", autonomy_hours)
    _positive("peak_load_kw", peak_load_kw, allow_zero=True)
    usable_fraction = spec.max_soc - spec.min_soc
    nominal = required_load_kwh / (spec.discharge_efficiency * usable_fraction)
    return BatterySizing(
        nominal_capacity_kwh=nominal,
        usable_capacity_kwh=nominal * usable_fraction,
        required_discharge_power_kw=peak_load_kw,
    )


@dataclass(frozen=True)
class BatteryHour:
    pv_kwh: float
    load_kwh: float
    soc: float
    charge_kwh: float
    discharge_kwh: float
    grid_import_kwh: float
    grid_export_kwh: float
    unserved_kwh: float


@dataclass(frozen=True)
class BatterySimulation:
    hours: tuple[BatteryHour, ...]
    final_soc: float
    total_grid_import_kwh: float
    total_grid_export_kwh: float
    total_unserved_kwh: float


def simulate_battery(
    pv_kwh: Sequence[float],
    load_kwh: Sequence[float],
    spec: BatterySpec,
    *,
    timestep_hours: float = 1.0,
    grid_available: Sequence[bool] | None = None,
) -> BatterySimulation:
    """Chronological PV/load dispatch with an AC-coupled battery abstraction."""
    spec.validate()
    if len(pv_kwh) != len(load_kwh):
        raise ValueError("pv_kwh and load_kwh must have equal lengths")
    _positive("timestep_hours", timestep_hours)
    if grid_available is None:
        grid_available = [True] * len(pv_kwh)
    if len(grid_available) != len(pv_kwh):
        raise ValueError("grid_available must match the energy series length")

    stored = spec.capacity_kwh * spec.initial_soc
    min_energy = spec.capacity_kwh * spec.min_soc
    max_energy = spec.capacity_kwh * spec.max_soc
    rows: list[BatteryHour] = []

    for index, (pv, load, grid) in enumerate(zip(pv_kwh, load_kwh, grid_available)):
        _positive(f"pv_kwh[{index}]", float(pv), allow_zero=True)
        _positive(f"load_kwh[{index}]", float(load), allow_zero=True)
        surplus = max(0.0, float(pv) - float(load))
        deficit = max(0.0, float(load) - float(pv))
        charge = min(
            surplus,
            spec.max_charge_kw * timestep_hours,
            max(0.0, max_energy - stored) / spec.charge_efficiency,
        )
        stored += charge * spec.charge_efficiency
        remaining_deficit = deficit
        discharge = 0.0
        if remaining_deficit and stored > min_energy:
            discharge = min(
                remaining_deficit,
                spec.max_discharge_kw * timestep_hours,
                (stored - min_energy) * spec.discharge_efficiency,
            )
            stored -= discharge / spec.discharge_efficiency
            remaining_deficit -= discharge

        grid_import = remaining_deficit if grid else 0.0
        unserved = remaining_deficit if not grid else 0.0
        grid_export = max(0.0, surplus - charge) if grid else 0.0
        rows.append(BatteryHour(
            pv_kwh=float(pv), load_kwh=float(load),
            soc=stored / spec.capacity_kwh, charge_kwh=charge,
            discharge_kwh=discharge, grid_import_kwh=grid_import,
            grid_export_kwh=grid_export, unserved_kwh=unserved,
        ))

    return BatterySimulation(
        hours=tuple(rows), final_soc=stored / spec.capacity_kwh,
        total_grid_import_kwh=sum(x.grid_import_kwh for x in rows),
        total_grid_export_kwh=sum(x.grid_export_kwh for x in rows),
        total_unserved_kwh=sum(x.unserved_kwh for x in rows),
    )


@dataclass(frozen=True)
class SandStoreSpec:
    """Sensible-heat store represented by a lumped, well-mixed thermal mass."""

    mass_kg: float
    specific_heat_kj_per_kg_k: float = 0.84
    usable_delta_temperature_k: float = 500.0
    standing_loss_fraction_per_day: float = 0.01
    max_charge_kw_th: float = 10.0
    max_discharge_kw_th: float = 10.0

    def validate(self) -> None:
        _positive("mass_kg", self.mass_kg)
        _positive("specific_heat_kj_per_kg_k", self.specific_heat_kj_per_kg_k)
        _positive("usable_delta_temperature_k", self.usable_delta_temperature_k)
        _positive("max_charge_kw_th", self.max_charge_kw_th, allow_zero=True)
        _positive("max_discharge_kw_th", self.max_discharge_kw_th, allow_zero=True)
        if not 0 <= self.standing_loss_fraction_per_day < 1:
            raise ValueError("standing_loss_fraction_per_day must be in [0, 1)")


def size_sand_store(
    required_thermal_kwh: float,
    specific_heat_kj_per_kg_k: float = 0.84,
    usable_delta_temperature_k: float = 500.0,
    usable_fraction: float = 1.0,
) -> float:
    """Return required sand mass in kg for a sensible-heat capacity target."""
    _positive("required_thermal_kwh", required_thermal_kwh, allow_zero=True)
    _positive("specific_heat_kj_per_kg_k", specific_heat_kj_per_kg_k)
    _positive("usable_delta_temperature_k", usable_delta_temperature_k)
    if not 0 < usable_fraction <= 1:
        raise ValueError("usable_fraction must be in (0, 1]")
    return required_thermal_kwh * 3600 / (
        specific_heat_kj_per_kg_k * usable_delta_temperature_k * usable_fraction
    )


@dataclass(frozen=True)
class ThermalHour:
    stored_kwh_th: float
    charge_kwh_th: float
    delivered_kwh_th: float
    unmet_kwh_th: float
    standing_loss_kwh_th: float


@dataclass(frozen=True)
class ThermalSimulation:
    hours: tuple[ThermalHour, ...]
    final_stored_kwh_th: float
    total_unmet_kwh_th: float
    total_standing_loss_kwh_th: float


def simulate_sand_store(
    charge_kwh_th: Sequence[float],
    demand_kwh_th: Sequence[float],
    spec: SandStoreSpec,
    *,
    timestep_hours: float = 1.0,
    initial_fraction: float = 0.0,
) -> ThermalSimulation:
    """Simulate a lumped sensible-heat store; losses are applied each step."""
    spec.validate()
    if len(charge_kwh_th) != len(demand_kwh_th):
        raise ValueError("charge and demand series must have equal lengths")
    _positive("timestep_hours", timestep_hours)
    if not 0 <= initial_fraction <= 1:
        raise ValueError("initial_fraction must be in [0, 1]")
    capacity = spec.mass_kg * spec.specific_heat_kj_per_kg_k * spec.usable_delta_temperature_k / 3600
    stored = capacity * initial_fraction
    rows: list[ThermalHour] = []
    loss_rate = 1 - (1 - spec.standing_loss_fraction_per_day) ** (timestep_hours / 24)

    for index, (charge_in, demand) in enumerate(zip(charge_kwh_th, demand_kwh_th)):
        _positive(f"charge_kwh_th[{index}]", float(charge_in), allow_zero=True)
        _positive(f"demand_kwh_th[{index}]", float(demand), allow_zero=True)
        loss = stored * loss_rate
        stored -= loss
        charge = min(float(charge_in), spec.max_charge_kw_th * timestep_hours, capacity - stored)
        stored += charge
        available = min(float(demand), spec.max_discharge_kw_th * timestep_hours, stored)
        stored -= available
        rows.append(ThermalHour(
            stored_kwh_th=stored, charge_kwh_th=charge,
            delivered_kwh_th=available, unmet_kwh_th=float(demand) - available,
            standing_loss_kwh_th=loss,
        ))

    return ThermalSimulation(
        hours=tuple(rows), final_stored_kwh_th=stored,
        total_unmet_kwh_th=sum(x.unmet_kwh_th for x in rows),
        total_standing_loss_kwh_th=sum(x.standing_loss_kwh_th for x in rows),
    )


@dataclass(frozen=True)
class HydrogenSpec:
    """Simplified electricity-to-hydrogen-to-electricity chain."""

    electrolyzer_efficiency_lhv: float = 0.70
    fuel_cell_efficiency_lhv: float = 0._unset
    hydrogen_lhv_kwh_per_kg: float = 33.33
    electrolyzer_max_kw: float = 5.0
    fuel_cell_max_kw: float = 3.0
    storage_capacity_kg: float = 10.0

    def validate(self) -> None:
        for name in ("electrolyzer_efficiency_lhv", "fuel_cell_efficiency_lhv"):
            value = getattr(self, name)
            if not 0 < value <= 1:
                raise ValueError(f"{name} must be in (0, 1]")
        _positive("hydrogen_lhv_kwh_per_kg", self.hydrogen_lhv_kwh_per_kg)
        _positive("electrolyzer_max_kw", self.electrolyzer_max_kw, allow_zero=True)
        _positive("fuel_cell_max_kw", self.fuel_cell_max_kw, allow_zero=True)
        _positive("storage_capacity_kg", self.storage_capacity_kg, allow_zero=True)

    @property
    def electricity_round_trip_efficiency(self) -> float:
        self.validate()
        return self.electrolyzer_efficiency_lhv * self.fuel_cell_efficiency_lhv


def size_hydrogen_storage(
    required_electricity_kwh: float,
    spec: HydrogenSpec,
    *,
    reserve_fraction: float = 0.0,
) -> float:
    """Hydrogen mass required to deliver the requested AC electricity."""
    spec.validate()
    _positive("required_electricity_kwh", required_electricity_kwh, allow_zero=True)
    if not 0 <= reserve_fraction < 1:
        raise ValueError("reserve_fraction must be in [0, 1)")
    delivered_per_kg = (
        spec.hydrogen_lhv_kwh_per_kg * spec.fuel_cell_efficiency_lhv
    )
    return required_electricity_kwh / (delivered_per_kg * (1 - reserve_fraction))
