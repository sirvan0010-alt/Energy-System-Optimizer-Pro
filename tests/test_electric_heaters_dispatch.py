from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.electric_heaters import ElectricHeaterSpec
from eso.optimization.oemof_adapter import DispatchInput, optimize_annual_dispatch
from eso.optimization.water_tank import WaterTankOptimizationSpec
from eso.water_tank_stratified import StratifiedWaterTankSpec


def _tank(n=8760):
    return WaterTankOptimizationSpec(
        tank=StratifiedWaterTankSpec(
            volume_litres=600,
            node_count=3,
            minimum_temperature_c=20.0,
            maximum_temperature_c=70.0,
            initial_node_temperatures_c=(20.0, 20.0, 20.0),
            node_ambient_ua_w_k=(0.5, 0.5, 0.5),
            inter_node_conductance_w_k=2.0,
        ),
        ambient_temperature_c=np.full(n, 20.0),
        max_charge_kw_th=3.0,
        max_discharge_kw_th=3.0,
    )


def _input(heaters, *, dc_pv=None, price=None, pv_dc_to_ac_efficiency=None, pv_inverter_limit_kw=None):
    n = 8760
    hours = np.arange(n) % 24
    heat = np.where((hours >= 18) & (hours < 24), 0.3, 0.0)
    return DispatchInput(
        timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        electric_demand_kw=np.full(n, 0.2),
        pv_available_kw=np.zeros(n),
        grid_import_limit_kw=8.0,
        grid_import_price_per_kwh=price if price is not None else np.full(n, 0.25),
        heat_demand_kw=heat,
        water_tank=_tank(n),
        electric_heaters=heaters,
        pv_dc_available_kw=dc_pv,
        pv_dc_to_ac_efficiency=pv_dc_to_ac_efficiency,
        pv_inverter_limit_kw=pv_inverter_limit_kw,
    )


def test_dc_pv_heater_uses_separate_dc_profile_and_injects_heat_at_selected_node():
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    n = 8760
    hours = np.arange(n) % 24
    dc_pv = np.where((hours >= 10) & (hours < 16), 1.5, 0.0)
    heater = ElectricHeaterSpec(
        name="horni_DC_spirala",
        supply_type="DC_PV",
        node_index=2,
        rated_power_kw=1.2,
        efficiency=0.98,
    )
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(_input([heater], dc_pv=dc_pv))

    assert result.electric_heater_power_kw.shape == (n, 1)
    assert result.electric_heater_heat_kw_th.shape == (n, 1)
    assert result.electric_heater_names == ("horni_DC_spirala",)
    assert result.dc_pv_used_kw.shape == (n,)
    assert result.dc_pv_used_kw.sum() > 0
    assert np.all(result.dc_pv_used_kw <= dc_pv + 1e-7)
    assert np.allclose(
        result.electric_heater_heat_kw_th[:, 0],
        result.electric_heater_power_kw[:, 0] * 0.98,
        atol=1e-8,
    )
    assert np.max(result.water_tank_max_abs_temperature_error_c) < 1e-6
    assert result.max_electric_balance_residual_kw < 1e-7


def test_ac_heater_shifts_grid_energy_from_high_to_low_tariff_hours():
    pytest.importorskip("oemof")
    n = 8760
    hours = np.arange(n) % 24
    price = np.where((hours >= 10) & (hours < 16), 0.05, 0.50)
    heater = ElectricHeaterSpec(
        name="horni_AC_spirala",
        supply_type="AC_GRID",
        node_index=2,
        rated_power_kw=1.2,
        efficiency=0.99,
    )
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(_input([heater], price=price))

    power = result.electric_heater_power_kw[:, 0]
    assert power.shape == (n,)
    assert power[(hours >= 10) & (hours < 16)].sum() > 0
    assert result.water_tank_discharge_kw_th[(hours >= 18) & (hours < 24)].sum() > 0
    assert np.max(result.water_tank_max_abs_temperature_error_c) < 1e-6
    assert result.max_electric_balance_residual_kw < 1e-7
    assert result.max_heat_balance_residual_kw < 1e-7


def test_heater_contract_rejects_dc_without_dc_pv_profile_and_bad_node():
    heater = ElectricHeaterSpec(
        name="DC",
        supply_type="DC_PV",
        node_index=3,
        rated_power_kw=1.0,
        efficiency=1.0,
    )
    with pytest.raises(ValueError, match="outside the tank"):
        heater.validate(8760, 3)

    good_node = ElectricHeaterSpec(
        name="DC",
        supply_type="DC_PV",
        node_index=0,
        rated_power_kw=1.0,
        efficiency=1.0,
    )
    with pytest.raises(ValueError, match="pv_dc_available_kw"):
        _input([good_node]).normalized()



def test_heater_bank_accepts_multiple_spirals_at_different_tank_heights():
    heaters = [
        ElectricHeaterSpec("lower_ac", "AC_GRID", 0, 1.0, 0.98),
        ElectricHeaterSpec("upper_ac", "AC_GRID", 2, 2.0, 0.99),
    ]
    normalized = _input(heaters).normalized()
    assert len(normalized["heaters"]) == 2
    assert [heater.node_index for heater in heaters] == [0, 2]

def test_heater_bank_rejects_duplicate_names():
    heater = ElectricHeaterSpec("same", "AC_GRID", 0, 1.0, 1.0)
    with pytest.raises(ValueError, match="unique"):
        _input([heater, heater]).normalized()



def test_dc_pv_profile_cannot_be_double_counted_as_ac_pv():
    from dataclasses import replace

    n = 8760
    dc_pv = np.full(n, 1.0)
    heater = ElectricHeaterSpec("DC", "DC_PV", 0, 1.0, 0.98)
    inputs = _input([heater], dc_pv=dc_pv)
    with pytest.raises(ValueError, match="must be zero when pv_dc_available_kw"):
        replace(inputs, pv_available_kw=dc_pv).normalized()


def test_shared_dc_bus_can_supply_dc_heater_and_ac_inverter():
    pytest.importorskip("oemof")
    n = 8760
    dc_pv = np.zeros(n)
    dc_pv[10:14] = 1.5
    heater = ElectricHeaterSpec(
        name="small_dc_heater",
        supply_type="DC_PV",
        node_index=2,
        rated_power_kw=0.1,
        efficiency=0.98,
    )
    pytest.importorskip("oemof")
    pytest.importorskip("pyomo")
    result = optimize_annual_dispatch(
        _input(
            [heater],
            dc_pv=dc_pv,
            pv_dc_to_ac_efficiency=0.95,
            pv_inverter_limit_kw=0.8,
        )
    )

    assert result.dc_pv_to_ac_kw is not None
    assert result.dc_pv_to_ac_kw[10:14].sum() > 0
    assert result.dc_pv_curtailment_kw is not None
    dc_heater = result.electric_heater_power_kw[:, 0]
    dc_inverter_input = result.dc_pv_to_ac_kw / 0.95
    assert np.allclose(
        result.dc_pv_used_kw,
        dc_heater + dc_inverter_input + result.dc_pv_curtailment_kw,
        atol=1e-7,
    )
    assert result.max_electric_balance_residual_kw < 1e-7
