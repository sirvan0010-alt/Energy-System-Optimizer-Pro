import pytest

from eso.water_tank_stratified import (
    StratifiedWaterTankSpec,
    simulate_stratified_water_tank,
)


def _spec(**overrides):
    values = {
        "volume_litres": 600,
        "node_count": 3,
        "minimum_temperature_c": 20,
        "maximum_temperature_c": 80,
        "initial_node_temperatures_c": (35, 50, 65),
        "node_ambient_ua_w_k": (1.0, 1.0, 1.5),
        "inter_node_conductance_w_k": 5.0,
    }
    values.update(overrides)
    return StratifiedWaterTankSpec(**values)


def test_stratified_tank_preserves_vertical_temperature_order_without_flow():
    result = simulate_stratified_water_tank(
        charge_power_kw_th=((0, 0, 0),),
        discharge_power_kw_th=((0, 0, 0),),
        spec=_spec(),
        ambient_temperature_c=20,
        timestep_hours=1,
    )
    temperatures = result.final_node_temperatures_c
    assert temperatures[0] <= temperatures[1] <= temperatures[2]
    assert result.max_abs_balance_residual_kwh_th < 1e-10


def test_inversion_mixing_restores_stable_order_and_conserves_energy():
    spec = _spec(initial_node_temperatures_c=(65, 35, 50), node_ambient_ua_w_k=(0, 0, 0),
                 inter_node_conductance_w_k=0)
    result = simulate_stratified_water_tank(
        charge_power_kw_th=((0, 0, 0),),
        discharge_power_kw_th=((0, 0, 0),),
        spec=spec,
    )
    temperatures = result.final_node_temperatures_c
    assert temperatures[0] <= temperatures[1] <= temperatures[2]
    assert sum(temperatures) == pytest.approx(150)
    assert temperatures == pytest.approx((50, 50, 50))
    assert result.hours[0].inversion_mixing_events > 0
    assert result.max_abs_balance_residual_kwh_th < 1e-10


def test_node_charge_and_discharge_obey_temperature_limits_and_report_shortfall():
    spec = _spec(initial_node_temperatures_c=(20, 50, 80), node_ambient_ua_w_k=(0, 0, 0),
                 inter_node_conductance_w_k=0)
    result = simulate_stratified_water_tank(
        charge_power_kw_th=((20, 0, 0),),
        discharge_power_kw_th=((0, 0, 20),),
        spec=spec,
    )
    row = result.hours[0]
    assert row.rejected_charge_kwh_th > 0
    assert row.unmet_discharge_kwh_th > 0
    assert all(20 <= t <= 80 for t in row.node_temperatures_c)
    assert row.balance_residual_kwh_th == pytest.approx(0, abs=1e-10)


def test_conduction_uses_stable_substeps_for_large_timestep():
    spec = _spec(inter_node_conductance_w_k=1000)
    result = simulate_stratified_water_tank(
        charge_power_kw_th=((0, 0, 0),),
        discharge_power_kw_th=((0, 0, 0),),
        spec=spec,
        timestep_hours=1,
    )
    assert all(20 <= t <= 80 for t in result.final_node_temperatures_c)
    assert result.max_abs_balance_residual_kwh_th < 1e-9


def test_stratified_tank_rejects_mismatched_node_series():
    with pytest.raises(ValueError, match="match node_count"):
        simulate_stratified_water_tank(
            charge_power_kw_th=((0, 0),),
            discharge_power_kw_th=((0, 0, 0),),
            spec=_spec(),
        )

def test_bottom_heater_buoyancy_mixing_is_resolved_inside_hourly_interval():
    spec = _spec(
        initial_node_temperatures_c=(20, 20, 20),
        node_ambient_ua_w_k=(0, 0, 0),
        inter_node_conductance_w_k=0,
    )
    coarse = simulate_stratified_water_tank(
        charge_power_kw_th=((3.0, 0.0, 0.0),),
        discharge_power_kw_th=((0.0, 0.0, 0.0),),
        spec=spec,
        mixing_substeps_per_timestep=1,
    )
    refined = simulate_stratified_water_tank(
        charge_power_kw_th=((3.0, 0.0, 0.0),),
        discharge_power_kw_th=((0.0, 0.0, 0.0),),
        spec=spec,
        mixing_substeps_per_timestep=12,
    )
    assert refined.total_charged_kwh_th == pytest.approx(3.0)
    assert refined.max_abs_balance_residual_kwh_th < 1e-10
    assert refined.hours[0].inversion_mixing_events > coarse.hours[0].inversion_mixing_events
    assert refined.final_node_temperatures_c[2] > spec.initial_node_temperatures_c[2]
    assert refined.final_node_temperatures_c[0] <= refined.final_node_temperatures_c[1]
    assert refined.final_node_temperatures_c[1] <= refined.final_node_temperatures_c[2]


def test_mixing_substep_count_must_be_a_positive_integer():
    with pytest.raises(ValueError, match="positive integer"):
        simulate_stratified_water_tank(
            charge_power_kw_th=((0, 0, 0),),
            discharge_power_kw_th=((0, 0, 0),),
            spec=_spec(),
            mixing_substeps_per_timestep=0,
        )
