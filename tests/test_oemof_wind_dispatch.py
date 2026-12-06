from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import DispatchInput, optimize_annual_dispatch


def _dispatch_input(wind):
    n = 8760
    return DispatchInput(
        timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        electric_demand_kw=np.full(n, 0.8),
        pv_available_kw=np.zeros(n),
        grid_import_limit_kw=3.0,
        grid_import_price_per_kwh=np.full(n, 0.25),
        wind_available_kw=wind,
    )


def test_wind_profile_is_validated_and_defaults_to_zero():
    n = 8760
    base = _dispatch_input(np.zeros(n))
    normalized = base.normalized()
    assert np.all(normalized["wind"] == 0.0)

    with pytest.raises(ValueError, match="wind_available_kw"):
        _dispatch_input(np.full(n - 1, 0.5)).normalized()

    with pytest.raises(ValueError, match="wind_available_kw"):
        _dispatch_input(np.full(n, -0.1)).normalized()


def test_8760h_wind_generation_is_dispatched_before_grid_import():
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    n = 8760
    wind = np.zeros(n)
    wind[100:500] = 1.2
    result = optimize_annual_dispatch(_dispatch_input(wind))

    assert result.wind_used_kw.shape == (n,)
    assert result.wind_used_kw.sum() == pytest.approx(0.8 * 400, abs=1e-6)
    assert np.all(result.wind_used_kw <= wind + 1e-7)
    assert np.all(result.grid_import_kw[100:500] < 1e-7)
    assert np.allclose(result.grid_import_kw[:100], 0.8, atol=1e-7)
    assert result.max_electric_balance_residual_kw < 1e-7
