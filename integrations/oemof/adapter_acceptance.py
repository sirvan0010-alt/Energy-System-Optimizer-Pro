"""Acceptance test for the ESO -> oemof production adapter.

Synthetic deterministic profiles validate interface and solver behavior only;
they are not measured household, weather, PV or heat-pump performance data.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from eso.optimization.oemof_adapter import DispatchInput, optimize_annual_dispatch


def main() -> None:
    index = pd.date_range("2025-01-01", periods=8760, freq="h", tz="UTC")
    hour = np.arange(8760) % 24
    day = np.arange(8760) // 24
    daylight = np.maximum(0.0, np.sin(np.pi * (hour - 6) / 12))
    seasonal = 0.35 + 0.65 * (
        0.5 + 0.5 * np.sin(2 * np.pi * (day - 80) / 365)
    )
    pv_available = 1.8 * daylight * seasonal
    electric_demand = 0.55 + 0.15 * (0.5 + 0.5 * np.sin(2 * np.pi * hour / 24))
    heat_demand = 0.9 + 0.25 * (0.5 + 0.5 * np.cos(2 * np.pi * (day - 15) / 365))
    cop = 2.5 + 1.0 * (0.5 + 0.5 * np.sin(2 * np.pi * (day - 30) / 365))
    price = np.full(8760, 0.24)

    result = optimize_annual_dispatch(
        DispatchInput(
            timestamps=index,
            electric_demand_kw=electric_demand,
            pv_available_kw=pv_available,
            grid_import_limit_kw=3.0,
            grid_import_price_per_kwh=price,
            heat_demand_kw=heat_demand,
            heat_pump_cop=cop,
        )
    )

    expected_hp_electric = heat_demand / cop
    expected_total_demand = electric_demand + expected_hp_electric
    expected_pv = np.minimum(pv_available, expected_total_demand)
    expected_grid = expected_total_demand - expected_pv
    dispatch_error = max(
        float(np.max(np.abs(result.pv_used_kw - expected_pv))),
        float(np.max(np.abs(result.grid_import_kw - expected_grid))),
        float(np.max(np.abs(result.heat_pump_electric_kw - expected_hp_electric))),
    )
    objective = float(np.sum(expected_grid * price))
    objective_error = abs(result.objective_cost - objective)

    if dispatch_error > 1e-6:
        raise AssertionError(f"Adapter differs from analytic dispatch by {dispatch_error:.3e} kW")
    if objective_error > 1e-6:
        raise AssertionError(f"Adapter objective differs from analytic cost by {objective_error:.3e}")
    if result.max_electric_balance_residual_kw > 1e-7:
        raise AssertionError("Electricity bus balance failed")
    if result.max_heat_balance_residual_kw > 1e-7:
        raise AssertionError("Heat bus balance failed")
    print("ESO production adapter 8760-hour acceptance: PASS")
    print(f"Grid import: {result.grid_import_kw.sum():.3f} kWh")
    print(f"PV used: {result.pv_used_kw.sum():.3f} kWh")
    print(f"Heat delivered: {result.heat_delivered_kw.sum():.3f} kWh")
    print(f"Maximum analytic dispatch deviation: {dispatch_error:.3e} kW")
    print(f"Maximum electricity balance residual: {result.max_electric_balance_residual_kw:.3e} kW")
    print(f"Maximum heat balance residual: {result.max_heat_balance_residual_kw:.3e} kW")
    print(f"Objective error: {objective_error:.3e}")


if __name__ == "__main__":
    main()
