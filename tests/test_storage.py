import pytest

from eso.storage import (
    BatterySpec,
    SandStoreSpec,
    simulate_battery,
    simulate_sand_store,
    size_battery,
    size_sand_store,
)


def test_battery_dispatch_respects_soc_and_power_limits():
    spec = BatterySpec(10, 2, 2, initial_soc=0.5)
    result = simulate_battery([4, 0], [0, 4], spec)
    assert result.hours[0].charge_kwh == pytest.approx(2)
    assert result.hours[1].discharge_kwh == pytest.approx(2)
    assert result.hours[0].soc <= spec.max_soc
    assert result.hours[1].soc >= spec.min_soc
    assert result.total_grid_export_kwh == pytest.approx(2)
    assert result.total_grid_import_kwh == pytest.approx(2)


def test_battery_outage_reports_unserved_energy():
    spec = BatterySpec(2, 2, 1, initial_soc=0.5)
    result = simulate_battery([0], [3], spec, grid_available=[False])
    assert result.total_unserved_kwh == pytest.approx(2.232)
    assert result.total_grid_import_kwh == 0


def test_battery_sizing_accounts_for_soc_window_and_efficiency():
    spec = BatterySpec(10, 5, 5, discharge_efficiency=0.9, min_soc=0.1, max_soc=0.9)
    sizing = size_battery(7.2, 4, 2, spec)
    assert sizing.nominal_capacity_kwh == pytest.approx(10)
    assert sizing.required_discharge_power_kw == 2


def test_sand_mass_uses_sensible_heat_capacity():
    mass = size_sand_store(100, 0.84, 500)
    assert mass == pytest.approx(857.142857)


def test_sand_store_tracks_losses_and_unmet_heat():
    spec = SandStoreSpec(
        mass_kg=100, specific_heat_kj_per_kg_k=1,
        usable_delta_temperature_k=36, standing_loss_fraction_per_day=0.24,
        max_charge_kw_th=10, max_discharge_kw_th=10,
    )
    result = simulate_sand_store([1, 0], [0, 1], spec)
    assert result.hours[1].standing_loss_kwh_th > 0
    assert result.total_unmet_kwh_th > 0



def test_battery_and_sand_store_report_storage_balance_residuals():
    battery = simulate_battery(
        [4, 0, 1], [0, 4, 0],
        BatterySpec(10, 2, 2, charge_efficiency=0.94, discharge_efficiency=0.93),
    )
    assert battery.max_abs_storage_balance_residual_kwh < 1e-10
    assert all(abs(row.storage_balance_residual_kwh) < 1e-10 for row in battery.hours)

    sand = simulate_sand_store(
        [2, 0, 1], [0, 1, 1],
        SandStoreSpec(
            mass_kg=1000, specific_heat_kj_per_kg_k=1,
            usable_delta_temperature_k=36, standing_loss_fraction_per_day=0.1,
            max_charge_kw_th=5, max_discharge_kw_th=5,
        ),
    )
    assert sand.max_abs_storage_balance_residual_kwh < 1e-10
    assert all(abs(row.storage_balance_residual_kwh) < 1e-10 for row in sand.hours)
