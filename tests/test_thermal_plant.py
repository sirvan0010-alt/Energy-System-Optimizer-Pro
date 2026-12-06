import pytest

from eso.thermal_plant import (
    SandThermalModuleSpec,
    SandThermalPlantSpec,
    SandThermalPlantState,
    SharedHeatExchangerSpec,
    dispatch_thermal_plant_step,
    initial_plant_state,
)


def plant():
    return SandThermalPlantSpec(
        modules=(
            SandThermalModuleSpec(
                "sand-a", 100.0, 40.0, 400.0, 30.0, 15.0,
                initial_temperature_c=200.0,
            ),
            SandThermalModuleSpec(
                "sand-b", 100.0, 40.0, 400.0, 30.0, 15.0,
                initial_temperature_c=40.0,
            ),
        ),
        heat_exchanger=SharedHeatExchangerSpec(
            ua_kw_per_k=0.25,
            maximum_heat_transfer_kw_th=30.0,
            minimum_approach_temperature_k=5.0,
            secondary_mass_flow_kg_s=0.2,
            maximum_supply_temperature_c=55.0,
            pump_power_kw_e=0.08,
            fan_power_kw_e=0.12,
        ),
    )


def test_modular_plant_charges_selected_module_and_counts_auxiliaries():
    spec = plant()
    result = dispatch_thermal_plant_step(
        spec, initial_plant_state(spec),
        source_surplus_kw_th=10.0, heat_demand_kw_th=0.0,
        secondary_return_temperature_c=30.0, timestep_hours=1.0,
    )
    assert result.charge_input_kwh_th == pytest.approx(10.0)
    assert result.charge_conversion_loss_kwh_th == pytest.approx(0.10)
    assert result.heat_delivered_kwh_th == pytest.approx(0.0)
    assert result.discharge_conversion_loss_kwh_th == pytest.approx(0.0)
    assert result.state.module_energy_kwh_th[0] > 0
    assert result.state.module_energy_kwh_th[1] == pytest.approx(0.0)
    assert result.auxiliary_electricity_kwh_e == pytest.approx(0.20)
    assert abs(result.energy_balance_residual_kwh_th) < 1e-9


def test_shared_heat_exchanger_limits_delivery_and_computes_supply_temperature():
    spec = plant()
    result = dispatch_thermal_plant_step(
        spec, initial_plant_state(spec), source_surplus_kw_th=0.0,
        heat_demand_kw_th=50.0, secondary_return_temperature_c=30.0,
        timestep_hours=1.0,
    )
    assert 0 < result.heat_delivered_kwh_th <= result.heat_exchanger_limit_kw_th
    assert result.heat_delivered_kwh_th <= 15.0
    assert result.discharge_conversion_loss_kwh_th == pytest.approx(
        result.heat_delivered_kwh_th / 0.98 - result.heat_delivered_kwh_th
    )
    assert result.charge_conversion_loss_kwh_th == pytest.approx(0.0)
    assert result.secondary_supply_temperature_c <= 55.0
    assert result.auxiliary_electricity_kwh_e == pytest.approx(0.20)
    assert abs(result.energy_balance_residual_kwh_th) < 1e-9


def test_plant_applies_standing_losses_and_rejects_bad_state():
    spec = plant()
    state = initial_plant_state(spec)
    result = dispatch_thermal_plant_step(
        spec, state, source_surplus_kw_th=0.0, heat_demand_kw_th=0.0,
        secondary_return_temperature_c=30.0, timestep_hours=24.0,
    )
    assert result.standing_loss_kwh_th > 0
    assert result.auxiliary_electricity_kwh_e == 0
    assert result.state.module_energy_kwh_th[0] < state.module_energy_kwh_th[0]
    with pytest.raises(ValueError, match="State module count"):
        dispatch_thermal_plant_step(
            spec, SandThermalPlantState((1.0,)), source_surplus_kw_th=0.0,
            heat_demand_kw_th=0.0, secondary_return_temperature_c=30.0,
        )
