from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import DispatchInput, optimize_annual_dispatch
from eso.wind import WindTurbineSpec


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



def test_turbine_power_curve_generates_dispatch_profile_without_manual_kw_input():
    n = 8760
    speed = np.zeros(n)
    speed[100:500] = 10.0
    turbine = WindTurbineSpec(
        rated_power_kw=1.2,
        hub_height_m=10.0,
        power_curve_kw=((0.0, 0.0), (3.0, 0.0), (10.0, 1.2), (25.0, 1.2), (26.0, 0.0)),
        cut_in_speed_m_s=3.0,
        rated_speed_m_s=10.0,
        cut_out_speed_m_s=25.0,
    )
    inputs = DispatchInput(
        timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        electric_demand_kw=np.full(n, 0.8),
        pv_available_kw=np.zeros(n),
        grid_import_limit_kw=3.0,
        grid_import_price_per_kwh=np.full(n, 0.25),
        wind_turbine=turbine,
        wind_speed_m_s=speed,
    )
    normalized = inputs.normalized()
    assert normalized["wind"].sum() == pytest.approx(1.2 * 400, abs=1e-7)

    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(inputs)
    assert result.wind_used_kw.sum() == pytest.approx(0.8 * 400, abs=1e-6)
    assert np.all(result.grid_import_kw[100:500] < 1e-7)
    assert result.max_electric_balance_residual_kw < 1e-7


def test_wind_contract_rejects_double_supplied_profile_and_speed_curve():
    n = 8760
    turbine = WindTurbineSpec(
        rated_power_kw=1.0,
        hub_height_m=10.0,
        power_curve_kw=((0.0, 0.0), (3.0, 0.0), (10.0, 1.0), (25.0, 1.0), (26.0, 0.0)),
        cut_in_speed_m_s=3.0,
        rated_speed_m_s=10.0,
        cut_out_speed_m_s=25.0,
    )
    with pytest.raises(ValueError, match="not both"):
        DispatchInput(
            timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
            electric_demand_kw=np.full(n, 0.8),
            pv_available_kw=np.zeros(n),
            grid_import_limit_kw=3.0,
            grid_import_price_per_kwh=np.full(n, 0.25),
            wind_available_kw=np.ones(n),
            wind_turbine=turbine,
            wind_speed_m_s=np.full(n, 10.0),
        ).normalized()
