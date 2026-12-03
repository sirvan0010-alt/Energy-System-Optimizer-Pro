"""Transparent first-pass technology models.

These are screening-level defaults, not manufacturer guarantees. Replace them
with sourced, location-specific and product-specific records before design use.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class TechnologyEstimate:
    name: str
    capacity: float
    unit: str
    annual_output: float
    capex_eur: float
    assumptions: tuple[str, ...]


def estimate_pv(area_m2: float, specific_yield_kwh_per_kwp: float = 950.0,
                module_density_kwp_per_m2: float = 0.20,
                capex_eur_per_kwp: float = 1100.0) -> TechnologyEstimate:
    kwp = max(0.0, area_m2 * module_density_kwp_per_m2)
    return TechnologyEstimate(
        "Photovoltaics", round(kwp, 2), "kWp",
        round(kwp * specific_yield_kwh_per_kwp, 1),
        round(kwp * capex_eur_per_kwp, 0),
        ("Screening estimate only", "Yield depends on location, orientation, tilt and shading"),
    )


def estimate_heat_pump(annual_space_heat_kwh: float, annual_dhw_kwh: float,
                       seasonal_cop: float = 3.0) -> TechnologyEstimate:
    if seasonal_cop <= 0:
        raise ValueError("seasonal_cop must be > 0")
    useful_heat = max(0.0, annual_space_heat_kwh) + max(0.0, annual_dhw_kwh)
    electricity = useful_heat / seasonal_cop
    return TechnologyEstimate(
        "Heat pump (generic)", 0.0, "kW thermal - sizing requires design heat loss",
        round(electricity, 1), 0.0,
        ("Annual energy does not determine peak heat-pump output",
         "A building heat-loss calculation and flow-temperature curve are required"),
    )


def estimate_ev_energy(annual_km: float, kwh_per_100km: float) -> float:
    if annual_km < 0 or kwh_per_100km < 0:
        raise ValueError("EV distance and consumption must be nonnegative")
    return annual_km * kwh_per_100km / 100.0
