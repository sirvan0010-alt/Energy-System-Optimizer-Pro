import pytest

from eso.battery_lifecycle import (
    BatteryAgeingSpec,
    BatteryPowerDeratingCurve,
    BatteryThermalSpec,
    simulate_battery_lifecycle,
)
from eso.storage import BatterySpec


def _inputs(*, initial_temperature_c=25.0, cycle_fade=0.0, calendar_fade=0.0):
    battery = BatterySpec(
        capacity_kwh=10.0,
        max_charge_kw=4.0,
        max_discharge_kw=4.0,
        charge_efficiency=0.95,
        discharge_efficiency=0.94,
        min_soc=0.10,
        max_soc=0.90,
        initial_soc=0.50,
    )
    thermal = BatteryThermalSpec(
        thermal_capacity_kwh_per_k=2.0,
        thermal_conductance_kw_per_k=0.1,
        heat_fraction_of_conversion_loss=0.7,
        minimum_operating_temperature_c=0.0,
        maximum_operating_temperature_c=45.0,
    )
    ageing = BatteryAgeingSpec(
        cycle_fade_fraction_per_efc=cycle_fade,
        calendar_fade_fraction_per_day_ref=calendar_fade,
        reference_temperature_c=25.0,
        activation_energy_j_mol=30000.0,
        reference_c_rate=0.5,
        cycle_rate_exponent=0.5,
        minimum_capacity_fraction=0.70,
    )
    curve = BatteryPowerDeratingCurve(
        points_c_fraction=((0.0, 0.25), (20.0, 1.0), (40.0, 0.5))
    )
    return battery, thermal, ageing, curve, initial_temperature_c


def test_ac_energy_balance_and_conversion_losses_close():
    battery, thermal, ageing, curve, initial = _inputs()
    result = simulate_battery_lifecycle(
        [2.0, 0.0], [0.0, 1.5], [25.0, 25.0],
        battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps[0].charge_ac_kwh == pytest.approx(2.0)
    assert result.steps[1].discharge_ac_kwh == pytest.approx(1.5)
    assert (
        result.steps[0].external_conversion_loss_kwh
        + result.steps[0].battery_heat_generated_kwh
    ) == pytest.approx(result.steps[0].conversion_loss_kwh)
    assert result.max_abs_energy_balance_residual_kwh < 1e-10
    assert result.max_abs_thermal_balance_residual_kwh < 1e-10


def test_power_derating_is_interpolated_from_temperature_curve():
    battery, thermal, ageing, curve, initial = _inputs(initial_temperature_c=10.0)
    result = simulate_battery_lifecycle(
        [10.0], [0.0], [10.0], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps[0].power_derating_fraction == pytest.approx(0.625)
    assert result.steps[0].charge_ac_kwh == pytest.approx(2.5)


def test_no_extrapolation_outside_power_curve():
    battery, thermal, ageing, curve, initial = _inputs(initial_temperature_c=-5.0)
    result = simulate_battery_lifecycle(
        [2.0], [0.0], [25.0], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps[0].charge_ac_kwh == 0
    assert result.steps[0].status == "TEMPERATURE_LIMIT"


def test_outside_curve_but_inside_operating_limits_is_zero_power():
    battery, thermal, ageing, curve, initial = _inputs(initial_temperature_c=42.0)
    result = simulate_battery_lifecycle(
        [2.0], [0.0], [25.0], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps[0].charge_ac_kwh == 0
    assert result.steps[0].status == "OUTSIDE_DERATING_CURVE"


def test_battery_temperature_responds_to_conversion_heat():
    battery, thermal, ageing, curve, initial = _inputs()
    result = simulate_battery_lifecycle(
        [4.0], [0.0], [25.0], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps[0].battery_heat_generated_kwh > 0
    assert result.final_temperature_c > initial
    assert result.max_abs_thermal_balance_residual_kwh < 1e-10


def test_calendar_and_cycle_fade_reduce_capacity_and_preserve_soc():
    battery, thermal, ageing, curve, initial = _inputs(
        cycle_fade=0.001, calendar_fade=0.0001
    )
    result = simulate_battery_lifecycle(
        [2.0], [0.0], [25.0], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.final_available_capacity_kwh < battery.capacity_kwh
    assert result.total_capacity_fade_kwh > 0
    assert result.total_aging_energy_unavailable_kwh > 0
    assert result.steps[0].soc == pytest.approx(0.69, rel=1e-8)
    assert result.max_abs_energy_balance_residual_kwh < 1e-10


def test_calendar_fade_is_accelerated_by_higher_temperature():
    battery, thermal, ageing, curve, _ = _inputs(calendar_fade=0.001)
    warm = simulate_battery_lifecycle(
        [0.0], [0.0], [40.0], battery, thermal, ageing, curve,
        initial_temperature_c=40.0,
    )
    cool = simulate_battery_lifecycle(
        [0.0], [0.0], [10.0], battery, thermal, ageing, curve,
        initial_temperature_c=10.0,
    )
    assert warm.total_capacity_fade_kwh > cool.total_capacity_fade_kwh


def test_rejects_simultaneous_charge_and_discharge():
    battery, thermal, ageing, curve, initial = _inputs()
    with pytest.raises(ValueError, match="Simultaneous"):
        simulate_battery_lifecycle(
            [1.0], [1.0], [25.0], battery, thermal, ageing, curve,
            initial_temperature_c=initial,
        )


def test_rejects_series_length_mismatch_and_invalid_curve():
    battery, thermal, ageing, curve, initial = _inputs()
    with pytest.raises(ValueError, match="must match"):
        simulate_battery_lifecycle(
            [1.0], [], [25.0], battery, thermal, ageing, curve,
            initial_temperature_c=initial,
        )
    with pytest.raises(ValueError):
        BatteryPowerDeratingCurve(((20.0, 0.5), (20.0, 0.8))).validate()


def test_empty_series_returns_initial_state():
    battery, thermal, ageing, curve, initial = _inputs()
    result = simulate_battery_lifecycle(
        [], [], [], battery, thermal, ageing, curve,
        initial_temperature_c=initial,
    )
    assert result.steps == ()
    assert result.final_soc == battery.initial_soc
    assert result.final_temperature_c == initial
    assert result.final_available_capacity_kwh == battery.capacity_kwh



def test_end_of_life_stops_future_dispatch():
    battery, thermal, ageing, curve, initial = _inputs(calendar_fade=0.99)
    ageing = BatteryAgeingSpec(
        cycle_fade_fraction_per_efc=0.0,
        calendar_fade_fraction_per_day_ref=0.99,
        reference_temperature_c=25.0,
        activation_energy_j_mol=0.0,
        reference_c_rate=0.5,
        cycle_rate_exponent=0.0,
        minimum_capacity_fraction=0.70,
    )
    result = simulate_battery_lifecycle(
        [0.5, 2.0], [0.0, 0.0], [25.0, 25.0],
        battery, thermal, ageing, curve,
        initial_temperature_c=initial,
        timestep_hours=24.0,
    )
    assert result.steps[0].status == "END_OF_LIFE"
    assert result.final_available_capacity_kwh == pytest.approx(7.0)
    assert result.steps[1].charge_ac_kwh == 0.0
    assert result.steps[1].status == "END_OF_LIFE"
