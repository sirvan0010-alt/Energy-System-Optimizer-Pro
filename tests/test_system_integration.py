from random import Random

import pytest

from eso.storage import BatterySpec
from eso.system import HybridSystemSpec, optimize_storage_sizes, simulate_hybrid
from eso.thermal import ElectricBoilerSpec, HeatPumpSpec, LpgBoilerSpec


def test_grid_supplies_heat_pump_and_electrical_load():
    spec = HybridSystemSpec(
        BatterySpec(8, 2, 2, min_soc=0.1, max_soc=0.9, initial_soc=0.1),
        heat_pump=HeatPumpSpec(8, ((-10, 2), (0, 3), (10, 4))),
    )
    result = simulate_hybrid(
        [0], [1], [6], spec, outdoor_temperature_c=[0], grid_available=[True]
    )
    row = result.hours[0]
    assert row.heat_pump_heat_kwh_th == pytest.approx(6)
    assert row.heat_pump_electric_kwh_e == pytest.approx(2)
    assert row.heat_pump_ambient_heat_kwh_th == pytest.approx(4)
    assert row.grid_import_kwh == pytest.approx(3)
    assert result.unmet_heat_kwh_th == pytest.approx(0)
    assert result.max_abs_electrical_bus_residual_kwh < 1e-10
    assert result.max_abs_thermal_bus_residual_kwh_th < 1e-10


def test_grid_supplies_electric_boiler_with_conversion_losses():
    spec = HybridSystemSpec(
        BatterySpec(4, 1, 1, min_soc=0.1, max_soc=0.9, initial_soc=0.1),
        electric_boiler=ElectricBoilerSpec(5, 0.95),
        thermal_source_order=("electric_boiler",),
    )
    result = simulate_hybrid([0], [1], [4], spec, grid_available=[True])
    row = result.hours[0]
    assert row.electric_boiler_heat_kwh_th == pytest.approx(4)
    assert row.electric_boiler_electric_kwh_e == pytest.approx(4 / 0.95)
    assert row.electric_boiler_conversion_loss_kwh == pytest.approx(4 / 0.95 - 4)
    assert row.grid_import_kwh == pytest.approx(1 + 4 / 0.95)
    assert result.max_abs_electrical_bus_residual_kwh < 1e-10
    assert result.max_abs_thermal_bus_residual_kwh_th < 1e-10


def test_lpg_boiler_supplies_heat_during_total_electrical_island():
    spec = HybridSystemSpec(
        BatterySpec(4, 1, 1, min_soc=0.1, max_soc=0.9, initial_soc=0.1),
        heat_pump=HeatPumpSpec(8, ((-10, 2), (0, 3), (10, 4))),
        electric_boiler=ElectricBoilerSpec(5),
        lpg_boiler=LpgBoilerSpec(7, 0.9),
    )
    result = simulate_hybrid(
        [0], [1], [6], spec, grid_available=[False], outdoor_temperature_c=[0]
    )
    row = result.hours[0]
    assert row.heat_pump_heat_kwh_th == pytest.approx(0)
    assert row.electric_boiler_heat_kwh_th == pytest.approx(0)
    assert row.lpg_boiler_heat_kwh_th == pytest.approx(6)
    assert row.lpg_fuel_kwh_lhv == pytest.approx(6 / 0.9)
    assert row.lpg_boiler_conversion_loss_kwh == pytest.approx(6 / 0.9 - 6)
    assert result.unmet_heat_kwh_th == pytest.approx(0)
    assert result.unmet_electricity_kwh == pytest.approx(1)
    assert result.grid_import_kwh == 0
    assert result.max_abs_thermal_bus_residual_kwh_th < 1e-10


def test_pv_wind_battery_thermal_store_and_grid_outage_balances():
    spec = HybridSystemSpec(
        BatterySpec(6, 2, 2, min_soc=0.1, max_soc=0.9, initial_soc=0.5),
        water_capacity_kwh_th=3,
        water_charge_kw_th=2,
        water_discharge_kw_th=2,
        sand_capacity_kwh_th=2,
        sand_charge_kw_th=1,
        sand_discharge_kw_th=1,
        heat_pump=HeatPumpSpec(4, ((-10, 2), (0, 3), (10, 4))),
        lpg_boiler=LpgBoilerSpec(5, 0.9),
    )
    result = simulate_hybrid(
        [4, 0, 0], [1, 1, 1], [0, 2, 3], spec,
        wind_kwh=[1, 0, 0],
        outdoor_temperature_c=[0, 0, -5],
        grid_available=[False, False, False],
    )
    assert result.total_wind_kwh == pytest.approx(1)
    assert result.grid_import_kwh == 0
    assert result.max_abs_electrical_bus_residual_kwh < 1e-10
    assert result.max_abs_thermal_bus_residual_kwh_th < 1e-10
    assert result.max_abs_battery_residual_kwh < 1e-10
    assert result.max_abs_sand_residual_kwh_th < 1e-10
    assert result.max_abs_water_residual_kwh_th < 1e-10
    assert all(row.unmet_electricity_kwh >= 0 for row in result.hours)
    assert all(row.unmet_heat_kwh_th >= 0 for row in result.hours)


def test_grid_import_limit_applies_to_base_load_and_heat_pump_together():
    spec = HybridSystemSpec(
        BatterySpec(4, 1, 1, min_soc=0.1, max_soc=0.9, initial_soc=0.1),
        grid_import_limit_kw=2,
        heat_pump=HeatPumpSpec(8, ((-10, 2), (0, 3), (10, 4))),
    )
    result = simulate_hybrid(
        [0], [1], [6], spec, grid_available=[True], outdoor_temperature_c=[0]
    )
    assert result.grid_import_kwh == pytest.approx(2)
    assert result.hours[0].heat_pump_heat_kwh_th == pytest.approx(3)
    assert result.unmet_heat_kwh_th == pytest.approx(3)
    assert result.max_abs_electrical_bus_residual_kwh < 1e-10


def test_rejects_mismatched_wind_and_temperature_profiles():
    spec = HybridSystemSpec(BatterySpec(4, 1, 1))
    with pytest.raises(ValueError):
        simulate_hybrid([0], [0], [0], spec, wind_kwh=[0, 1])
    with pytest.raises(ValueError):
        simulate_hybrid([0], [0], [0], spec, outdoor_temperature_c=[0, 1])


def test_optimizer_uses_configured_heat_pump_and_grid_supply():
    template = HybridSystemSpec(
        BatterySpec(2, 0.01, 0.01, min_soc=0.1, max_soc=0.9, initial_soc=0.5),
        grid_available=True,
        heat_pump=HeatPumpSpec(8, ((0, 3), (10, 4))),
    )
    result = optimize_storage_sizes(
        [0], [0], [6],
        battery_capacities_kwh=[2],
        sand_capacities_kwh_th=[0],
        water_capacities_kwh_th=[0],
        system_template=template,
        outdoor_temperature_c=[0],
        grid_available=[True],
    )
    assert result[0]["unmet_heat_kwh_th"] == pytest.approx(0)
    assert result[0]["grid_import_kwh"] > 0
    assert result[0]["max_abs_electrical_bus_residual_kwh"] < 1e-10
    assert result[0]["max_abs_thermal_bus_residual_kwh_th"] < 1e-10


def test_optimizer_without_thermal_plant_reports_unmet_heat_explicitly():
    result = optimize_storage_sizes(
        [0], [0], [6],
        battery_capacities_kwh=[2],
        sand_capacities_kwh_th=[0],
        water_capacities_kwh_th=[0],
    )
    assert result[0]["unmet_heat_kwh_th"] == pytest.approx(6)


def test_randomized_hybrid_dispatch_closes_all_energy_balances():
    rng = Random(20261205)
    for _ in range(1000):
        battery = BatterySpec(
            12, 3, 3, min_soc=0.1, max_soc=0.9,
            initial_soc=rng.uniform(0.1, 0.9),
            charge_efficiency=0.93, discharge_efficiency=0.94,
        )
        spec = HybridSystemSpec(
            battery,
            sand_capacity_kwh_th=rng.uniform(0, 8),
            sand_charge_kw_th=rng.uniform(0, 3),
            sand_discharge_kw_th=rng.uniform(0, 3),
            water_capacity_kwh_th=rng.uniform(0, 8),
            water_charge_kw_th=rng.uniform(0, 3),
            water_discharge_kw_th=rng.uniform(0, 3),
            grid_import_limit_kw=5,
            heat_pump=HeatPumpSpec(6, ((-10, 2), (0, 3), (10, 4), (20, 5))),
            electric_boiler=ElectricBoilerSpec(4, 0.97),
            lpg_boiler=LpgBoilerSpec(5, 0.90),
        )
        n = 24
        result = simulate_hybrid(
            [rng.uniform(0, 8) for _ in range(n)],
            [rng.uniform(0, 6) for _ in range(n)],
            [rng.uniform(0, 8) for _ in range(n)],
            spec,
            outdoor_temperature_c=[rng.uniform(-15, 30) for _ in range(n)],
            grid_available=[rng.choice((True, False)) for _ in range(n)],
        )
        assert result.max_abs_electrical_bus_residual_kwh < 1e-9
        assert result.max_abs_thermal_bus_residual_kwh_th < 1e-9
        assert result.max_abs_battery_residual_kwh < 1e-9
        assert result.max_abs_sand_residual_kwh_th < 1e-9
        assert result.max_abs_water_residual_kwh_th < 1e-9
