from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import (
    DispatchInput,
    WaterTankOptimizationSpec,
    optimize_annual_dispatch,
)
from eso.water_tank_stratified import StratifiedWaterTankSpec


def _tank_spec(n=8760, **overrides):
    values = {
        "tank": StratifiedWaterTankSpec(
            volume_litres=600,
            node_count=3,
            minimum_temperature_c=20.0,
            maximum_temperature_c=70.0,
            initial_node_temperatures_c=(20.0, 20.0, 20.0),
            node_ambient_ua_w_k=(0.5, 0.5, 0.5),
            inter_node_conductance_w_k=2.0,
        ),
        "ambient_temperature_c": np.full(n, 20.0),
        "max_charge_kw_th": 3.0,
        "max_discharge_kw_th": 3.0,
    }
    values.update(overrides)
    return WaterTankOptimizationSpec(**values)


def _dispatch_input(water_tank=None, n=8760, **overrides):
    values = {
        "timestamps": pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        "electric_demand_kw": np.full(n, 0.5),
        "pv_available_kw": np.zeros(n),
        "grid_import_limit_kw": 8.0,
        "grid_import_price_per_kwh": np.resize(np.array([0.05, 0.45]), n),
        "heat_demand_kw": np.full(n, 1.2),
        "heat_pump_cop": np.full(n, 3.0),
        "heat_pump_max_thermal_kw": 4.2,
        "water_tank": water_tank,
    }
    values.update(overrides)
    return DispatchInput(**values)


def test_water_tank_contract_requires_heat_bus_and_ambient_below_minimum():
    with pytest.raises(ValueError, match="requires heat_demand_kw"):
        _dispatch_input(
            water_tank=_tank_spec(), heat_demand_kw=None, heat_pump_cop=None,
            heat_pump_max_thermal_kw=None,
        ).normalized()

    with pytest.raises(ValueError, match="must not exceed minimum_temperature_c"):
        _dispatch_input(
            water_tank=_tank_spec(ambient_temperature_c=np.full(8760, 21.0))
        ).normalized()


def test_water_tank_contract_rejects_unstable_initial_profile():
    tank = StratifiedWaterTankSpec(
        volume_litres=600,
        node_count=3,
        minimum_temperature_c=20.0,
        maximum_temperature_c=70.0,
        initial_node_temperatures_c=(40.0, 30.0, 50.0),
    )
    with pytest.raises(ValueError, match="stably stratified"):
        _tank_spec(tank=tank).validate(8760)


def test_8760h_water_tank_dispatch_matches_stratified_physical_replay():
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(
        _dispatch_input(water_tank=_tank_spec())
    )

    charge = result.water_tank_charge_kw_th
    discharge = result.water_tank_discharge_kw_th
    temperatures = result.water_tank_node_temperatures_c
    assert charge.shape == (8760, 3)
    assert discharge.shape == (8760, 3)
    assert temperatures.shape == (8760, 3)
    assert charge.sum() > 0
    assert discharge.sum() > 0
    assert np.all(charge.sum(axis=1) * discharge.sum(axis=1) < 1e-8)
    assert np.all(charge.sum(axis=1) <= 3.0 + 1e-7)
    assert np.all(discharge.sum(axis=1) <= 3.0 + 1e-7)
    assert np.all(temperatures >= 20.0 - 1e-7)
    assert np.all(temperatures <= 70.0 + 1e-7)
    assert np.all(np.diff(temperatures, axis=1) >= -1e-7)
    assert result.water_tank_max_abs_temperature_error_c < 1e-6
    assert result.water_tank_max_abs_energy_balance_residual_kwh_th < 1e-8
    assert result.water_tank_stored_energy_kwh_th.shape == (8760,)
    assert result.water_tank_standing_loss_kwh_th.sum() > 0

    heat_bus_residual = (
        result.heat_delivered_kw
        + discharge.sum(axis=1)
        - 1.2
        - charge.sum(axis=1)
    )
    assert np.max(np.abs(heat_bus_residual)) < 1e-7



def test_water_tank_heat_pump_requires_explicit_thermal_rating():
    with pytest.raises(ValueError, match="heat_pump_max_thermal_kw is required"):
        _dispatch_input(
            water_tank=_tank_spec(),
            heat_pump_max_thermal_kw=None,
        ).normalized()
