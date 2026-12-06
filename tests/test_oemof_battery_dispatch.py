from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.battery_lifecycle import (
    BatteryAgeingSpec,
    BatteryPowerDeratingCurve,
    BatteryThermalSpec,
)
from eso.optimization.oemof_adapter import (
    BatteryOptimizationSpec,
    DispatchInput,
)
from eso.storage import BatterySpec


def battery_spec(n=8760, **overrides):
    values = {
        "battery": BatterySpec(
            capacity_kwh=4.0,
            max_charge_kw=2.0,
            max_discharge_kw=2.0,
            charge_efficiency=0.95,
            discharge_efficiency=0.94,
            min_soc=0.10,
            max_soc=0.90,
            initial_soc=0.50,
        ),
        "thermal": BatteryThermalSpec(
            thermal_capacity_kwh_per_k=2.0,
            thermal_conductance_kw_per_k=0.08,
            heat_fraction_of_conversion_loss=0.5,
            minimum_operating_temperature_c=0.0,
            maximum_operating_temperature_c=45.0,
        ),
        "ageing": BatteryAgeingSpec(
            cycle_fade_fraction_per_efc=0.00001,
            calendar_fade_fraction_per_day_ref=0.000001,
            reference_temperature_c=25.0,
            activation_energy_j_mol=30000.0,
            reference_c_rate=0.5,
            cycle_rate_exponent=0.5,
            minimum_capacity_fraction=0.70,
        ),
        "power_derating_curve": BatteryPowerDeratingCurve(
            points_c_fraction=((0.0, 0.5), (20.0, 1.0), (40.0, 0.8), (45.0, 0.0))
        ),
        "ambient_temperature_c": np.full(n, 20.0),
        "initial_temperature_c": 20.0,
        "wear_cost_per_kwh_dc": 0.002,
    }
    values.update(overrides)
    return BatteryOptimizationSpec(**values)


def dispatch_input(battery=None, n=8760, **overrides):
    values = {
        "timestamps": pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        "electric_demand_kw": np.full(n, 0.8),
        "pv_available_kw": np.zeros(n),
        "grid_import_limit_kw": 5.0,
        "grid_import_price_per_kwh": np.resize(np.array([0.08, 0.42]), n),
        "battery": battery,
    }
    values.update(overrides)
    return DispatchInput(**values)


def test_battery_contract_requires_matching_finite_ambient_profile():
    spec = battery_spec(ambient_temperature_c=np.full(10, np.nan))
    with pytest.raises(ValueError, match="ambient_temperature_c"):
        spec.validate(10)


def test_battery_contract_rejects_negative_wear_cost():
    spec = battery_spec(wear_cost_per_kwh_dc=-0.01)
    with pytest.raises(ValueError, match="wear_cost_per_kwh_dc"):
        spec.validate(8760)


def test_dispatch_contract_validates_battery_against_annual_index():
    data = dispatch_input(battery=battery_spec()).normalized()
    assert data["battery"] is not None
    assert data["battery"]["ambient_temperature_c"].shape == (8760,)


def test_dispatch_contract_rejects_battery_profile_length_mismatch():
    with pytest.raises(ValueError, match="ambient_temperature_c"):
        dispatch_input(battery=battery_spec(8759)).normalized()


def test_battery_dispatch_uses_storage_and_returns_physical_replay():
    pytest.importorskip("oemof")
    from eso.optimization.oemof_adapter import optimize_annual_dispatch

    result = optimize_annual_dispatch(
        dispatch_input(battery=battery_spec())
    )
    assert np.sum(result.battery_charge_kw) > 0
    assert np.sum(result.battery_discharge_kw) > 0
    assert np.all(result.battery_soc >= 0.10 - 1e-7)
    assert np.all(result.battery_soc <= 0.90 + 1e-7)
    assert np.all(result.battery_charge_kw * result.battery_discharge_kw < 1e-8)
    assert np.max(result.battery_temperature_c) <= 45.0 + 1e-6
    assert result.battery_max_abs_energy_balance_residual_kwh < 1e-7
    assert result.battery_max_abs_thermal_balance_residual_kwh < 1e-7
    assert result.battery_optimization_iterations >= 1
    assert np.all(result.battery_available_capacity_kwh <= 4.0 + 1e-7)
    assert np.all(np.diff(result.battery_available_capacity_kwh) <= 1e-10)
    assert result.battery_capacity_fade_kwh.sum() > 0
    assert result.battery_efc_increment.sum() > 0
    assert np.all(result.battery_temperature_c >= 0.0 - 1e-6)
