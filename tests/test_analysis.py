from eso.analysis import analyze_project
from eso.config import ProjectConfig, TechnologySelection
from eso.technology import estimate_ev_energy, estimate_pv


def test_pv_estimate_is_area_based():
    result = estimate_pv(50)
    assert result.capacity == 10.0
    assert result.annual_output == 9500.0


def test_ev_energy():
    assert estimate_ev_energy(10000, 20) == 2000


def test_disabling_pv_removes_generation():
    cfg = ProjectConfig(technologies=TechnologySelection(pv="disabled", heat_pump="disabled"))
    result = analyze_project(cfg)
    assert result["pv_capacity_kwp"] == 0
    assert result["pv_generation_kwh"] == 0


def test_heat_pump_uses_annual_heat_and_cop_screening():
    cfg = ProjectConfig(annual_heating_demand_kwh=9000, annual_dhw_kwh=3000,
                        technologies=TechnologySelection(pv="disabled", heat_pump="enabled"))
    result = analyze_project(cfg)
    assert result["heat_pump_electricity_kwh"] == 4000


def test_invalid_self_sufficiency_rejected():
    cfg = ProjectConfig(target_self_sufficiency_pct=120)
    try:
        analyze_project(cfg)
    except ValueError as exc:
        assert "between 0 and 100" in str(exc)
    else:
        raise AssertionError("Expected validation error")
