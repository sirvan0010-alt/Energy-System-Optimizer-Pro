"""First-pass annual energy balance and transparent scenario screening."""
from dataclasses import asdict

from .config import ProjectConfig
from .technology import estimate_ev_energy, estimate_heat_pump, estimate_pv


def analyze_project(config: ProjectConfig) -> dict:
    config.validate()
    tech = config.technologies
    ev_kwh = estimate_ev_energy(config.ev_annual_km, config.ev_consumption_kwh_per_100km)
    base_electricity = config.annual_electricity_kwh + ev_kwh
    hp = None
    if tech.heat_pump != "disabled":
        hp = estimate_heat_pump(config.annual_heating_demand_kwh, config.annual_dhw_kwh)
        electricity_demand = base_electricity + hp.annual_output
    else:
        electricity_demand = base_electricity

    pv = None
    if tech.pv != "disabled":
        pv = estimate_pv(config.roof_pv_area_m2)

    pv_generation = pv.annual_output if pv else 0.0
    direct_screening = min(pv_generation, electricity_demand)
    annual_import_before_storage = max(0.0, electricity_demand - direct_screening)
    annual_export_before_storage = max(0.0, pv_generation - direct_screening)
    self_sufficiency = (
        100.0 * direct_screening / electricity_demand if electricity_demand else 100.0
    )

    warnings = [
        "This is an annual screening balance, not an hourly simulation.",
        "PV self-consumption is approximated; storage, seasonal mismatch and load timing are not yet simulated.",
        "Heat-pump capacity cannot be selected from annual heat demand alone.",
        "No wind, sand-storage, battery dispatch or outage performance is calculated in this prototype.",
    ]
    if tech.wind != "disabled":
        warnings.append("Wind is selected for evaluation but no site-specific wind model is implemented yet.")
    if tech.sand_storage != "disabled":
        warnings.append("Sand/ high-temperature storage is selected but requires a validated thermal model.")
    if tech.v2h != "disabled":
        warnings.append("V2H is selected; vehicle, charger, grid-code and warranty compatibility must be verified.")

    return {
        "project_name": config.name,
        "annual_electricity_demand_kwh": round(electricity_demand, 1),
        "ev_demand_kwh": round(ev_kwh, 1),
        "heat_pump_electricity_kwh": round(hp.annual_output, 1) if hp else 0.0,
        "pv_capacity_kwp": pv.capacity if pv else 0.0,
        "pv_generation_kwh": round(pv_generation, 1),
        "screening_self_sufficiency_pct": round(self_sufficiency, 1),
        "annual_grid_import_screening_kwh": round(annual_import_before_storage, 1),
        "annual_surplus_screening_kwh": round(annual_export_before_storage, 1),
        "technology_estimates": [asdict(x) for x in [pv, hp] if x is not None],
        "automation": {
            "platform": config.automation.platform,
            "protocols": config.automation.protocols,
            "include_io_list": config.automation.include_io_list,
            "include_control_concept": config.automation.include_control_concept,
        },
        "warnings": warnings,
    }
