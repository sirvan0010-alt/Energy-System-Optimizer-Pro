"""User-owned project configuration.

Technology choices are per project. 'auto' means the optimizer may consider
that technology; 'disabled' excludes it. This module intentionally contains
no manufacturer-specific assumptions.
"""
from dataclasses import dataclass, field
from typing import Literal

TechnologyMode = Literal["auto", "enabled", "disabled"]


@dataclass
class TechnologySelection:
    pv: TechnologyMode = "auto"
    wind: TechnologyMode = "disabled"
    heat_pump: TechnologyMode = "auto"
    electric_battery: TechnologyMode = "auto"
    hot_water_storage: TechnologyMode = "auto"
    sand_storage: TechnologyMode = "disabled"
    ev_smart_charging: TechnologyMode = "auto"
    v2h: TechnologyMode = "disabled"
    biomass_backup: TechnologyMode = "disabled"
    micro_hydro: TechnologyMode = "disabled"
    hydrogen: TechnologyMode = "disabled"


@dataclass
class AutomationSelection:
    platform: str = "recommend"
    protocols: list[str] = field(default_factory=lambda: ["Modbus TCP", "MQTT"])
    include_io_list: bool = True
    include_control_concept: bool = True


@dataclass
class ProjectConfig:
    name: str = "My energy project"
    building_type: str = "detached_house"
    country: str = "CZ"
    annual_electricity_kwh: float = 5000.0
    annual_heating_demand_kwh: float = 10000.0
    annual_dhw_kwh: float = 2500.0
    ev_annual_km: float = 12000.0
    ev_consumption_kwh_per_100km: float = 18.0
    grid_available: bool = True
    grid_import_limit_kw: float = 3.68
    roof_pv_area_m2: float = 60.0
    wind_resource_class: str = "unknown"
    budget_eur: float | None = None
    target_self_sufficiency_pct: float = 60.0
    objective: str = "balanced"
    technologies: TechnologySelection = field(default_factory=TechnologySelection)
    automation: AutomationSelection = field(default_factory=AutomationSelection)

    def validate(self) -> None:
        nonnegative = {
            "annual_electricity_kwh": self.annual_electricity_kwh,
            "annual_heating_demand_kwh": self.annual_heating_demand_kwh,
            "annual_dhw_kwh": self.annual_dhw_kwh,
            "ev_annual_km": self.ev_annual_km,
            "ev_consumption_kwh_per_100km": self.ev_consumption_kwh_per_100km,
            "grid_import_limit_kw": self.grid_import_limit_kw,
            "roof_pv_area_m2": self.roof_pv_area_m2,
        }
        for name, value in nonnegative.items():
            if value < 0:
                raise ValueError(f"{name} must be >= 0")
        if not 0 <= self.target_self_sufficiency_pct <= 100:
            raise ValueError("target_self_sufficiency_pct must be between 0 and 100")
        if self.budget_eur is not None and self.budget_eur < 0:
            raise ValueError("budget_eur must be >= 0")
