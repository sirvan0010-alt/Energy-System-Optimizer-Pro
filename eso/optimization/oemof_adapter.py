"""Production-facing oemof dispatch adapter (first electrical/heat-pump slice).

The adapter deliberately optimizes only the explicitly represented carriers.
Thermal stores, batteries, export, building dynamics and sand-bed physics are
not silently approximated here; they will be added through explicit contracts.
All power inputs are kW, prices are currency/kWh, and intervals are hourly.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite

import numpy as np
import pandas as pd


def _series(
    name: str, values: Sequence[float], n: int, *, nonnegative: bool = True
) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.shape != (n,):
        raise ValueError(f"{name} must contain exactly {n} hourly values")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} contains NaN or infinite values")
    if nonnegative and np.any(array < 0):
        raise ValueError(f"{name} must be non-negative")
    return array


@dataclass(frozen=True)
class DispatchInput:
    """Validated hourly dispatch boundary; no implicit unit conversions."""

    timestamps: Sequence[datetime]
    electric_demand_kw: Sequence[float]
    pv_available_kw: Sequence[float]
    grid_import_limit_kw: float
    grid_import_price_per_kwh: Sequence[float]
    heat_demand_kw: Sequence[float] | None = None
    heat_pump_cop: Sequence[float] | None = None

    def normalized(self) -> dict[str, object]:
        timestamps = pd.DatetimeIndex(self.timestamps)
        n = len(timestamps)
        if n not in (8760, 8784):
            raise ValueError("Annual dispatch requires 8760 or 8784 hourly intervals")
        if timestamps.tz is None:
            raise ValueError("timestamps must be timezone-aware")
        if not timestamps.is_monotonic_increasing or timestamps.has_duplicates:
            raise ValueError("timestamps must be strictly increasing and unique")
        deltas = timestamps[1:] - timestamps[:-1]
        if len(deltas) and not np.all(deltas == pd.Timedelta(hours=1)):
            raise ValueError("timestamps must have a continuous one-hour interval")
        if not isfinite(self.grid_import_limit_kw) or self.grid_import_limit_kw <= 0:
            raise ValueError("grid_import_limit_kw must be finite and > 0")

        electric = _series("electric_demand_kw", self.electric_demand_kw, n)
        pv = _series("pv_available_kw", self.pv_available_kw, n)
        price = _series("grid_import_price_per_kwh", self.grid_import_price_per_kwh, n)
        if self.heat_demand_kw is None and self.heat_pump_cop is not None:
            raise ValueError("heat_pump_cop cannot be supplied without heat_demand_kw")
        if self.heat_demand_kw is not None and self.heat_pump_cop is None:
            raise ValueError("heat_demand_kw requires an explicit heat_pump_cop series")
        heat = None
        cop = None
        if self.heat_demand_kw is not None:
            heat = _series("heat_demand_kw", self.heat_demand_kw, n)
            cop = _series("heat_pump_cop", self.heat_pump_cop if self.heat_pump_cop is not None else (), n)
            if np.any(cop <= 1.0):
                raise ValueError("heat_pump_cop must be > 1 for this heat-pump model")
        return {
            "timestamps": timestamps,
            "electric": electric,
            "pv": pv,
            "price": price,
            "heat": heat,
            "cop": cop,
            "grid_limit": float(self.grid_import_limit_kw),
        }


@dataclass(frozen=True)
class DispatchResult:
    timestamps: pd.DatetimeIndex
    pv_used_kw: np.ndarray
    grid_import_kw: np.ndarray
    electric_demand_kw: np.ndarray
    heat_pump_electric_kw: np.ndarray
    heat_delivered_kw: np.ndarray
    objective_cost: float
    max_electric_balance_residual_kw: float
    max_heat_balance_residual_kw: float


def optimize_annual_dispatch(inputs: DispatchInput, *, solver: str = "highs") -> DispatchResult:
    """Solve least-cost PV/grid dispatch with optional variable-COP heat pump.

    PV is treated as must-take up to its available power. Grid export and
    curtailment penalties are not represented in this first adapter version.
    A later extension must add them explicitly rather than infer them.
    """
    data = inputs.normalized()
    timestamps = data["timestamps"]
    electric = data["electric"]
    pv_available = data["pv"]
    price = data["price"]
    heat = data["heat"]
    cop = data["cop"]
    n = len(timestamps)

    # Keep the optional solver dependency out of the normal application import path.
    from oemof import solph

    electricity_bus = solph.Bus(label="electricity")
    nodes = [electricity_bus]
    pv_capacity_kw = max(float(np.max(pv_available)), 1e-12)
    pv_profile = pv_available / pv_capacity_kw
    pv = solph.components.Source(
        label="pv",
        outputs={electricity_bus: solph.Flow(
            nominal_capacity=pv_capacity_kw,
            maximum=pv_profile,
            variable_costs=0.0,
        )},
    )
    grid = solph.components.Source(
        label="grid",
        outputs={electricity_bus: solph.Flow(
            nominal_capacity=float(data["grid_limit"]),
            variable_costs=price,
        )},
    )
    electric_capacity_kw = max(float(np.max(electric)), 1e-12)
    electric_profile = electric / electric_capacity_kw
    electric_load = solph.components.Sink(
        label="electric_load",
        inputs={
            electricity_bus: solph.Flow(
                nominal_capacity=electric_capacity_kw, fix=electric_profile
            )
        },
    )
    nodes.extend((pv, grid, electric_load))
    heat_bus = None
    hp = None
    heat_load = None
    if heat is not None and cop is not None:
        heat_bus = solph.Bus(label="heat")
        hp = solph.components.Converter(
            label="heat_pump",
            inputs={electricity_bus: solph.Flow()},
            outputs={heat_bus: solph.Flow()},
            conversion_factors={heat_bus: cop},
        )
        heat_capacity_kw = max(float(np.max(heat)), 1e-12)
        heat_profile = heat / heat_capacity_kw
        heat_load = solph.components.Sink(
            label="heat_load",
            inputs={heat_bus: solph.Flow(nominal_capacity=heat_capacity_kw, fix=heat_profile)},
        )
        nodes.extend((heat_bus, hp, heat_load))

    energy_system = solph.EnergySystem(timeindex=timestamps, infer_last_interval=False)
    energy_system.add(*nodes)
    model = solph.Model(energy_system)
    results = model.solve(solver=solver)
    flows = results["flow"]

    def flow(source: str, target: str) -> np.ndarray:
        values = flows[(source, target)].to_numpy(dtype=float)
        if values.shape != (n,) or not np.isfinite(values).all():
            raise RuntimeError(f"Invalid optimized flow {source} -> {target}")
        return values

    pv_used = flow("pv", "electricity")
    grid_import = flow("grid", "electricity")
    electric_load_result = flow("electricity", "electric_load")
    hp_electric = np.zeros(n, dtype=float)
    heat_delivered = np.zeros(n, dtype=float)
    if hp is not None and heat_load is not None:
        hp_electric = flow("electricity", "heat_pump")
        heat_delivered = flow("heat_pump", "heat")
        heat_load_result = flow("heat", "heat_load")
        heat_residual = heat_delivered - heat_load_result
        max_heat_residual = float(np.max(np.abs(heat_residual)))
    else:
        max_heat_residual = 0.0

    electric_residual = pv_used + grid_import - electric_load_result - hp_electric
    max_electric_residual = float(np.max(np.abs(electric_residual)))
    if max_electric_residual > 1e-7 or max_heat_residual > 1e-7:
        raise RuntimeError("Optimized dispatch violates an energy-bus balance")
    if np.max(grid_import) > float(data["grid_limit"]) + 1e-7:
        raise RuntimeError("Optimized dispatch violates the grid import limit")

    objective = float(results.solver.objective)
    if not isfinite(objective):
        raise RuntimeError("Solver returned a non-finite objective")
    return DispatchResult(
        timestamps=timestamps,
        pv_used_kw=pv_used,
        grid_import_kw=grid_import,
        electric_demand_kw=electric_load_result,
        heat_pump_electric_kw=hp_electric,
        heat_delivered_kw=heat_delivered,
        objective_cost=objective,
        max_electric_balance_residual_kw=max_electric_residual,
        max_heat_balance_residual_kw=max_heat_residual,
    )
