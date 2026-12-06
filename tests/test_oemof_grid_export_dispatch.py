from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import DispatchInput, optimize_annual_dispatch


def _inputs(**overrides):
    n = 8760
    values = {
        "timestamps": pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        "electric_demand_kw": np.full(n, 0.8),
        "pv_available_kw": np.zeros(n),
        "grid_import_limit_kw": 3.0,
        "grid_import_price_per_kwh": np.full(n, 0.3),
    }
    values.update(overrides)
    return DispatchInput(**values)


def test_export_contract_requires_limit_and_price_profile():
    n = 8760
    with pytest.raises(ValueError, match="grid_export_price_per_kwh"):
        _inputs(grid_export_limit_kw=1.0).normalized()

    with pytest.raises(ValueError, match="grid_export_limit_kw"):
        _inputs(grid_export_price_per_kwh=np.full(n, 0.1)).normalized()

    with pytest.raises(ValueError, match="grid_export_limit_kw"):
        _inputs(grid_export_limit_kw=-1.0).normalized()

    with pytest.raises(ValueError, match="exactly 8760"):
        _inputs(
            grid_export_limit_kw=1.0,
            grid_export_price_per_kwh=np.full(n - 1, 0.1),
        ).normalized()


def test_surplus_pv_is_exported_without_simultaneous_grid_import():
    n = 8760
    pv = np.zeros(n)
    pv[100:104] = 1.2
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(
        _inputs(
            pv_available_kw=pv,
            grid_export_limit_kw=0.5,
            grid_export_price_per_kwh=np.full(n, 0.1),
        )
    )

    assert result.grid_export_kw[100:104] == pytest.approx(np.full(4, 0.4), abs=1e-7)
    assert np.all(result.grid_import_kw[100:104] < 1e-7)
    assert np.all(result.grid_import_kw * result.grid_export_kw < 1e-7)
    assert np.all(result.pv_curtailment_kw < 1e-7)
    assert result.max_electric_balance_residual_kw < 1e-7


def test_export_limit_is_respected_and_unexportable_pv_is_curtailed():
    n = 8760
    pv = np.zeros(n)
    pv[20:22] = 2.0
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(
        _inputs(
            pv_available_kw=pv,
            grid_export_limit_kw=0.2,
            grid_export_price_per_kwh=np.full(n, 0.1),
        )
    )

    assert np.all(result.grid_export_kw[20:22] <= 0.2 + 1e-7)
    assert result.pv_curtailment_kw[20:22] == pytest.approx(np.full(2, 1.0), abs=1e-7)
    assert np.all(result.grid_import_kw[20:22] < 1e-7)
    assert result.max_electric_balance_residual_kw < 1e-7
