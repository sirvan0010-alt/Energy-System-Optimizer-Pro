"""Transparent first-pass sizing equations for stratified hot-water storage."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class TankHeaterSizingSpec:
    daily_heat_demand_kwh_th: float
    usable_temperature_span_k: float
    available_charge_hours: float
    heater_efficiency: float
    reserve_fraction: float = 0.0
    installed_tank_volume_litres: float | None = None
    heater_count: int = 1
    maximum_total_heater_power_kw: float | None = None
    water_density_kg_m3: float = 1000.0
    specific_heat_kj_kg_k: float = 4.186

    def validate(self) -> None:
        for name in (
            "daily_heat_demand_kwh_th", "usable_temperature_span_k",
            "available_charge_hours", "heater_efficiency",
            "reserve_fraction", "water_density_kg_m3", "specific_heat_kj_kg_k",
        ):
            value = getattr(self, name)
            if not isfinite(value):
                raise ValueError(f"{name} must be finite")
        if self.daily_heat_demand_kwh_th <= 0 or self.usable_temperature_span_k <= 0:
            raise ValueError("Demand and usable temperature span must be > 0")
        if self.available_charge_hours <= 0 or not 0 < self.heater_efficiency <= 1:
            raise ValueError("Charge hours must be > 0 and efficiency in (0, 1]")
        if self.reserve_fraction < 0:
            raise ValueError("reserve_fraction must be >= 0")
        if self.water_density_kg_m3 <= 0 or self.specific_heat_kj_kg_k <= 0:
            raise ValueError("Water density and specific heat must be > 0")
        if isinstance(self.heater_count, bool) or not isinstance(self.heater_count, int) or self.heater_count < 1:
            raise ValueError("heater_count must be a positive integer")
        if self.installed_tank_volume_litres is not None and (
            not isfinite(self.installed_tank_volume_litres)
            or self.installed_tank_volume_litres <= 0
        ):
            raise ValueError("installed_tank_volume_litres must be finite and > 0")
        if self.maximum_total_heater_power_kw is not None and (
            not isfinite(self.maximum_total_heater_power_kw)
            or self.maximum_total_heater_power_kw <= 0
        ):
            raise ValueError("maximum_total_heater_power_kw must be finite and > 0")


@dataclass(frozen=True)
class TankHeaterSizingResult:
    design_daily_heat_kwh_th: float
    required_usable_storage_kwh_th: float
    required_tank_volume_litres: float
    installed_tank_usable_capacity_kwh_th: float | None
    required_total_heater_power_kw_e: float
    required_power_per_heater_kw_e: float
    actual_charge_hours_at_power_limit: float | None
    tank_volume_sufficient: bool | None
    heater_power_limit_satisfied: bool


def size_tank_and_heaters(spec: TankHeaterSizingSpec) -> TankHeaterSizingResult:
    """Size energy capacity and charge power from explicit demand and temperature span.

    Assumes a fully usable uniform temperature span and water properties supplied
    by the caller. It does not account for stratification dead volume, heat
    exchanger approach temperatures, standby losses or draw-off hydraulics.
    """
    spec.validate()
    design_demand = spec.daily_heat_demand_kwh_th * (1.0 + spec.reserve_fraction)
    specific_capacity_kwh_per_litre_k = (
        spec.water_density_kg_m3 / 1000.0
        * spec.specific_heat_kj_kg_k / 3600.0
    )
    usable_capacity_per_litre = specific_capacity_kwh_per_litre_k * spec.usable_temperature_span_k
    required_volume = design_demand / usable_capacity_per_litre
    required_heater_power = (
        design_demand / (spec.available_charge_hours * spec.heater_efficiency)
    )
    installed_capacity = None
    volume_sufficient = None
    if spec.installed_tank_volume_litres is not None:
        installed_capacity = (
            spec.installed_tank_volume_litres * usable_capacity_per_litre
        )
        volume_sufficient = installed_capacity >= design_demand
    power_satisfied = (
        spec.maximum_total_heater_power_kw is None
        or required_heater_power <= spec.maximum_total_heater_power_kw + 1e-9
    )
    actual_charge_hours = None
    if spec.maximum_total_heater_power_kw is not None:
        actual_charge_hours = design_demand / (
            spec.maximum_total_heater_power_kw * spec.heater_efficiency
        )
    return TankHeaterSizingResult(
        design_daily_heat_kwh_th=design_demand,
        required_usable_storage_kwh_th=design_demand,
        required_tank_volume_litres=required_volume,
        installed_tank_usable_capacity_kwh_th=installed_capacity,
        required_total_heater_power_kw_e=required_heater_power,
        required_power_per_heater_kw_e=required_heater_power / spec.heater_count,
        actual_charge_hours_at_power_limit=actual_charge_hours,
        tank_volume_sufficient=volume_sufficient,
        heater_power_limit_satisfied=power_satisfied,
    )
