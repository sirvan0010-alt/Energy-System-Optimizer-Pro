from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import DispatchInput


def make_input(**overrides):
    values = {
        "timestamps": pd.date_range("2025-01-01", periods=8760, freq="h", tz=UTC),
        "electric_demand_kw": np.full(8760, 0.8),
        "pv_available_kw": np.zeros(8760),
        "grid_import_limit_kw": 5.0,
        "grid_import_price_per_kwh": np.full(8760, 0.25),
    }
    values.update(overrides)
    return DispatchInput(**values)


def test_contract_accepts_complete_non_leap_year_in_utc():
    normalized = make_input().normalized()
    assert len(normalized["timestamps"]) == 8760
    assert normalized["electric"].shape == (8760,)


def test_contract_accepts_leap_year_with_8784_intervals():
    timestamps = pd.date_range("2024-01-01", periods=8784, freq="h", tz="UTC")
    normalized = make_input(
        timestamps=timestamps,
        electric_demand_kw=np.full(8784, 0.8),
        pv_available_kw=np.zeros(8784),
        grid_import_price_per_kwh=np.full(8784, 0.25),
    ).normalized()
    assert len(normalized["timestamps"]) == 8784


def test_contract_rejects_naive_timestamps():
    timestamps = pd.date_range("2025-01-01", periods=8760, freq="h")
    with pytest.raises(ValueError, match="timezone-aware"):
        make_input(timestamps=timestamps).normalized()


def test_contract_rejects_missing_hour():
    timestamps = pd.date_range("2025-01-01", periods=8760, freq="h", tz="UTC")
    timestamps = timestamps[:100].append(timestamps[100:] + pd.Timedelta(hours=1))
    with pytest.raises(ValueError, match="continuous one-hour"):
        make_input(timestamps=timestamps).normalized()


def test_contract_rejects_non_finite_profile():
    demand = np.full(8760, 0.8)
    demand[42] = np.nan
    with pytest.raises(ValueError, match="NaN or infinite"):
        make_input(electric_demand_kw=demand).normalized()


def test_contract_requires_explicit_cop_when_heat_demand_is_present():
    with pytest.raises(ValueError, match="requires an explicit"):
        make_input(heat_demand_kw=np.full(8760, 1.0)).normalized()


def test_contract_rejects_cop_at_or_below_one():
    with pytest.raises(ValueError, match="must be > 1"):
        make_input(
            heat_demand_kw=np.full(8760, 1.0),
            heat_pump_cop=np.ones(8760),
        ).normalized()


def test_contract_accepts_variable_cop_series():
    normalized = make_input(
        heat_demand_kw=np.full(8760, 1.0),
        heat_pump_cop=np.linspace(2.0, 4.0, 8760),
    ).normalized()
    assert normalized["cop"][0] == pytest.approx(2.0)
    assert normalized["cop"][-1] == pytest.approx(4.0)



def test_contract_accepts_negative_market_prices_as_explicit_inputs():
    n = 8760
    normalized = make_input(
        grid_import_price_per_kwh=np.linspace(-0.15, 0.35, n),
        grid_export_limit_kw=2.0,
        grid_export_price_per_kwh=np.linspace(-0.05, 0.12, n),
    ).normalized()
    assert normalized["price"].min() == pytest.approx(-0.15)
    assert normalized["grid_export_price"].min() == pytest.approx(-0.05)



def test_contract_rejects_heat_pump_rating_without_cop_profile():
    with pytest.raises(ValueError, match="requires heat_pump_cop"):
        make_input(
            heat_demand_kw=np.full(8760, 1.0),
            heat_pump_max_thermal_kw=3.0,
        ).normalized()
