"""Offline 8760-step oemof.solph integration smoke test.

This checks optimizer-engine compatibility; it is not the ESO production
orchestrator and not a validated building or heat-pump product model.
Power is expressed in kW and each interval is one hour, so interval energy
is numerically equal to the corresponding kWh value.
"""

from __future__ import annotations

import time

import numpy as np
from oemof import solph


def main() -> None:
    started = time.perf_counter()
    hours = np.arange(8760, dtype=float)

    # Deterministic synthetic profiles; these are not measured weather or TMY.
    hour_of_day = np.mod(hours, 24.0)
    day_of_year = np.floor(hours / 24.0)
    daylight = np.maximum(0.0, np.sin(np.pi * (hour_of_day - 6.0) / 12.0))
    seasonal = 0.35 + 0.65 * (
        0.5 + 0.5 * np.sin(2.0 * np.pi * (day_of_year - 80.0) / 365.0)
    )
    pv_availability = np.clip(daylight * seasonal, 0.0, 1.0)

    electric_demand_kw = 0.65 + 0.10 * (
        0.5 + 0.5 * np.sin(2.0 * np.pi * (hour_of_day - 8.0) / 24.0)
    )
    heat_demand_kw = 1.20 + 0.30 * (
        0.5 + 0.5 * np.cos(2.0 * np.pi * (day_of_year - 15.0) / 365.0)
    )
    heat_pump_cop = 3.0
    pv_capacity_kw = 1.5
    grid_limit_kw = 2.0
    grid_price_per_kwh = 0.25

    time_index = solph.create_time_index(2025, number=8760)
    energy_system = solph.EnergySystem(
        timeindex=time_index,
        infer_last_interval=False,
    )

    electricity_bus = solph.Bus(label="electricity")
    heat_bus = solph.Bus(label="heat")
    pv = solph.components.Source(
        label="pv",
        outputs={
            electricity_bus: solph.Flow(
                nominal_capacity=pv_capacity_kw,
                maximum=pv_availability,
                variable_costs=0.0,
            )
        },
    )
    grid = solph.components.Source(
        label="grid",
        outputs={
            electricity_bus: solph.Flow(
                nominal_capacity=grid_limit_kw,
                variable_costs=grid_price_per_kwh,
            )
        },
    )
    heat_pump = solph.components.Converter(
        label="heat_pump",
        inputs={electricity_bus: solph.Flow()},
        outputs={heat_bus: solph.Flow()},
        conversion_factors={heat_bus: heat_pump_cop},
    )
    electricity_load = solph.components.Sink(
        label="electricity_load",
        inputs={
            electricity_bus: solph.Flow(
                nominal_capacity=1.0,
                fix=electric_demand_kw,
            )
        },
    )
    heat_load = solph.components.Sink(
        label="heat_load",
        inputs={
            heat_bus: solph.Flow(
                nominal_capacity=1.0,
                fix=heat_demand_kw,
            )
        },
    )

    energy_system.add(
        electricity_bus,
        heat_bus,
        pv,
        grid,
        heat_pump,
        electricity_load,
        heat_load,
    )

    model = solph.Model(energy_system)
    results = model.solve(solver="highs")
    flows = results["flow"]

    pv_kw = flows[("pv", "electricity")].to_numpy(dtype=float)
    grid_kw = flows[("grid", "electricity")].to_numpy(dtype=float)
    hp_electric_kw = flows[("electricity", "heat_pump")].to_numpy(dtype=float)
    hp_heat_kw = flows[("heat_pump", "heat")].to_numpy(dtype=float)
    electric_load_kw = flows[("electricity", "electricity_load")].to_numpy(dtype=float)
    heat_load_kw = flows[("heat", "heat_load")].to_numpy(dtype=float)

    arrays = (pv_kw, grid_kw, hp_electric_kw, hp_heat_kw, electric_load_kw, heat_load_kw)
    if any(values.shape != (8760,) for values in arrays):
        raise AssertionError("The optimizer did not return exactly 8760 hourly flows.")
    if any(not np.isfinite(values).all() for values in arrays):
        raise AssertionError("The optimizer returned NaN or infinite flow values.")

    # Independent bus-balance checks, in kW per one-hour interval.
    electric_residual_kw = pv_kw + grid_kw - electric_load_kw - hp_electric_kw
    heat_residual_kw = hp_heat_kw - heat_load_kw
    max_electric_residual = float(np.max(np.abs(electric_residual_kw)))
    max_heat_residual = float(np.max(np.abs(heat_residual_kw)))

    # Analytic least-cost reference: use zero-marginal-cost PV before grid import.
    total_electric_demand_kw = electric_demand_kw + heat_demand_kw / heat_pump_cop
    expected_pv_kw = np.minimum(
        pv_capacity_kw * pv_availability,
        total_electric_demand_kw,
    )
    expected_grid_kw = total_electric_demand_kw - expected_pv_kw
    expected_objective = float(np.sum(expected_grid_kw) * grid_price_per_kwh)
    objective = float(results.solver.objective)
    objective_error = abs(objective - expected_objective)
    max_dispatch_error_kw = float(
        max(
            np.max(np.abs(pv_kw - expected_pv_kw)),
            np.max(np.abs(grid_kw - expected_grid_kw)),
            np.max(np.abs(hp_electric_kw - heat_demand_kw / heat_pump_cop)),
        )
    )

    if max_electric_residual > 1e-7:
        raise AssertionError(
            f"Electricity-bus balance residual too high: {max_electric_residual:.3e} kW"
        )
    if max_heat_residual > 1e-7:
        raise AssertionError(
            f"Heat-bus balance residual too high: {max_heat_residual:.3e} kW"
        )
    if max_dispatch_error_kw > 1e-6:
        raise AssertionError(
            f"Dispatch differs from the analytic optimum: {max_dispatch_error_kw:.3e} kW"
        )
    if objective_error > 1e-6:
        raise AssertionError(
            f"Solver objective differs from analytic grid cost: {objective_error:.3e}"
        )
    if np.max(grid_kw) > grid_limit_kw + 1e-8:
        raise AssertionError("Grid import limit was violated.")
    if np.min(pv_kw) < -1e-8 or np.min(grid_kw) < -1e-8:
        raise AssertionError("The optimizer returned a negative source flow.")

    elapsed_seconds = time.perf_counter() - started
    if elapsed_seconds > 60.0:
        raise AssertionError(
            f"8760-step optimizer smoke test exceeded 60 seconds: {elapsed_seconds:.2f}s"
        )

    print("oemof.solph 8760-hour sector-coupling smoke test: PASS")
    print("Intervals: 8760 (hourly, deterministic synthetic profiles)")
    print(f"PV generation: {pv_kw.sum():.3f} kWh")
    print(f"Grid import: {grid_kw.sum():.3f} kWh")
    print(f"Heat delivered: {heat_load_kw.sum():.3f} kWh")
    print(f"Electricity balance max residual: {max_electric_residual:.3e} kW")
    print(f"Heat balance max residual: {max_heat_residual:.3e} kW")
    print(f"Analytic dispatch max deviation: {max_dispatch_error_kw:.3e} kW")
    print(f"Objective: {objective:.6f} (analytic error {objective_error:.3e})")
    print(f"Elapsed: {elapsed_seconds:.3f} s")


if __name__ == "__main__":
    main()
