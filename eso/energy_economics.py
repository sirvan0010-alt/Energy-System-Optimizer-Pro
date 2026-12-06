"""Transparent lifecycle cash-flow comparison for user-defined energy scenarios."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class EnergyScenarioSpec:
    name: str
    initial_capex: float
    annual_grid_cost: float
    annual_export_revenue: float = 0.0
    annual_maintenance_cost: float = 0.0
    replacement_costs_by_year: tuple[tuple[int, float], ...] = ()
    residual_value_at_end: float = 0.0
    energy_autonomy_fraction: float | None = None

    def validate(self, analysis_years: int) -> None:
        if not self.name.strip():
            raise ValueError("Scenario name is required")
        for name in (
            "initial_capex", "annual_grid_cost", "annual_export_revenue",
            "annual_maintenance_cost", "residual_value_at_end",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if self.energy_autonomy_fraction is not None and (
            not isfinite(self.energy_autonomy_fraction)
            or not 0 <= self.energy_autonomy_fraction <= 1
        ):
            raise ValueError("energy_autonomy_fraction must be in [0, 1]")
        years = [year for year, _ in self.replacement_costs_by_year]
        if len(set(years)) != len(years):
            raise ValueError("Replacement years must be unique")
        for year, cost in self.replacement_costs_by_year:
            if isinstance(year, bool) or not isinstance(year, int) or not 1 <= year <= analysis_years:
                raise ValueError("Replacement year must be within the analysis period")
            if not isfinite(cost) or cost < 0:
                raise ValueError("Replacement costs must be finite and >= 0")


@dataclass(frozen=True)
class ScenarioEconomicResult:
    name: str
    annual_net_savings: float
    net_present_value: float
    simple_payback_years: float | None
    discounted_payback_years: float | None
    cumulative_cashflow: tuple[float, ...]
    energy_autonomy_fraction: float | None


def evaluate_energy_scenario(
    scenario: EnergyScenarioSpec,
    *,
    baseline_annual_grid_cost: float,
    analysis_years: int,
    discount_rate: float,
) -> ScenarioEconomicResult:
    """Evaluate incremental cash flows against an explicit baseline energy bill."""
    if not isfinite(baseline_annual_grid_cost) or baseline_annual_grid_cost < 0:
        raise ValueError("baseline_annual_grid_cost must be finite and >= 0")
    if isinstance(analysis_years, bool) or not isinstance(analysis_years, int) or analysis_years < 1:
        raise ValueError("analysis_years must be a positive integer")
    if not isfinite(discount_rate) or not 0 <= discount_rate < 1:
        raise ValueError("discount_rate must be in [0, 1)")
    scenario.validate(analysis_years)
    annual_savings = (
        baseline_annual_grid_cost - scenario.annual_grid_cost
        + scenario.annual_export_revenue - scenario.annual_maintenance_cost
    )
    replacements = dict(scenario.replacement_costs_by_year)
    discounted = [-scenario.initial_capex]
    cumulative = [-scenario.initial_capex]
    simple_payback = None
    discounted_payback = None
    discounted_cumulative = -scenario.initial_capex
    for year in range(1, analysis_years + 1):
        flow = annual_savings - replacements.get(year, 0.0)
        if year == analysis_years:
            flow += scenario.residual_value_at_end
        previous = cumulative[-1]
        cumulative.append(previous + flow)
        discounted_flow = flow / ((1.0 + discount_rate) ** year)
        discounted.append(discounted_flow)
        discounted_cumulative += discounted_flow
        if simple_payback is None and cumulative[-1] >= 0 and flow > 0:
            simple_payback = (year - 1) + max(0.0, -previous) / flow
        if discounted_payback is None and discounted_cumulative >= 0 and discounted_flow > 0:
            previous_discounted = discounted_cumulative - discounted_flow
            discounted_payback = (
                (year - 1) + max(0.0, -previous_discounted) / discounted_flow
            )
    npv = sum(discounted)
    return ScenarioEconomicResult(
        name=scenario.name,
        annual_net_savings=annual_savings,
        net_present_value=npv,
        simple_payback_years=simple_payback,
        discounted_payback_years=discounted_payback,
        cumulative_cashflow=tuple(cumulative),
        energy_autonomy_fraction=scenario.energy_autonomy_fraction,
    )


def compare_energy_scenarios(
    scenarios: tuple[EnergyScenarioSpec, ...],
    *,
    baseline_annual_grid_cost: float,
    analysis_years: int,
    discount_rate: float,
) -> tuple[ScenarioEconomicResult, ...]:
    """Evaluate named economy/balanced/autonomy options without inventing costs."""
    if len(scenarios) != 3:
        raise ValueError("Exactly three scenarios are required: economy, balanced, autonomy")
    names = {item.name for item in scenarios}
    if names != {"economy", "balanced", "autonomy"}:
        raise ValueError(
            "Scenario names must be exactly economy, balanced and autonomy"
        )
    return tuple(sorted(
        (
            evaluate_energy_scenario(
                item,
                baseline_annual_grid_cost=baseline_annual_grid_cost,
                analysis_years=analysis_years,
                discount_rate=discount_rate,
            )
            for item in scenarios
        ),
        key=lambda item: item.net_present_value,
        reverse=True,
    ))
