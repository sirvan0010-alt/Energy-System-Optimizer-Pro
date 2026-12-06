import pytest

from eso.energy_economics import (
    EnergyScenarioSpec,
    compare_energy_scenarios,
    evaluate_energy_scenario,
)


def test_lifecycle_economics_accounts_for_replacements_and_residual_value():
    result = evaluate_energy_scenario(
        EnergyScenarioSpec(
            name="balanced",
            initial_capex=100_000,
            annual_grid_cost=20_000,
            annual_maintenance_cost=2_000,
            replacement_costs_by_year=((5, 15_000),),
            residual_value_at_end=10_000,
            energy_autonomy_fraction=0.65,
        ),
        baseline_annual_grid_cost=40_000,
        analysis_years=10,
        discount_rate=0.05,
    )
    assert result.annual_net_savings == pytest.approx(18_000)
    assert len(result.cumulative_cashflow) == 11
    assert result.net_present_value > 0
    assert result.simple_payback_years is not None
    assert result.discounted_payback_years is not None
    assert result.energy_autonomy_fraction == pytest.approx(0.65)


def test_three_scenario_comparison_ranks_by_npv_without_default_cost_assumptions():
    scenarios = (
        EnergyScenarioSpec("economy", 40_000, 30_000),
        EnergyScenarioSpec("balanced", 80_000, 20_000),
        EnergyScenarioSpec("autonomy", 140_000, 12_000, energy_autonomy_fraction=0.9),
    )
    result = compare_energy_scenarios(
        scenarios,
        baseline_annual_grid_cost=40_000,
        analysis_years=15,
        discount_rate=0.04,
    )
    assert len(result) == 3
    assert result[0].net_present_value >= result[1].net_present_value >= result[2].net_present_value


def test_economics_rejects_duplicate_or_invalid_replacement_years():
    with pytest.raises(ValueError, match="unique"):
        evaluate_energy_scenario(
            EnergyScenarioSpec("x", 1, 1, replacement_costs_by_year=((2, 1), (2, 3))),
            baseline_annual_grid_cost=2,
            analysis_years=5,
            discount_rate=0.05,
        )


def test_three_scenario_comparison_requires_the_three_named_design_options():
    with pytest.raises(ValueError, match="exactly economy, balanced and autonomy"):
        compare_energy_scenarios(
            (
                EnergyScenarioSpec("low", 1, 1),
                EnergyScenarioSpec("mid", 2, 1),
                EnergyScenarioSpec("high", 3, 1),
            ),
            baseline_annual_grid_cost=2,
            analysis_years=10,
            discount_rate=0.05,
        )
