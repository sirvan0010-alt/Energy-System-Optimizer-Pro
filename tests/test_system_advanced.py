import pytest

from eso.advanced_storage import (
    SandGeometry,
    WaterTank,
    chemistry_preset,
    simulate_water_tank,
    size_sand_geometry,
    size_water_tank,
)
from eso.storage import BatterySpec
from eso.system import HybridSystemSpec, automation_concept, optimize_storage_sizes, simulate_hybrid


def test_chemistry_presets():
    assert chemistry_preset("LFP").max_soc > chemistry_preset("NMC").max_soc
    assert "construction" in chemistry_preset("LI_POLYMER").note


def test_sand_geometry():
    sized = size_sand_geometry(100, cylinder_height_m=2)
    assert sized.ideal_capacity_kwh_th == pytest.approx(100)
    geom = SandGeometry(sized.mass_kg, 1600, .84, 500, sized.cylinder_diameter_m, 2, .2, 20, 400)
    geom.validate()
    assert geom.estimated_standing_loss_kw > 0


def test_water_tank_sizing_and_simulation():
    sized = size_water_tank(10, usable_delta_temperature_k=40)
    assert sized.capacity_kwh_th == pytest.approx(10)
    assert sized.volume_litres == pytest.approx(215.0, rel=.01)
    tank = WaterTank(sized.volume_litres, heater_power_kw=6, heat_exchanger_power_kw=5,
                     standing_loss_w_per_k=2, initial_temperature_c=35)
    result = simulate_water_tank([6, 0], [0, 3], tank)
    assert result.total_charged_kwh_th > 0
    assert result.total_delivered_kwh_th > 0
    assert result.final_temperature_c < tank.maximum_temperature_c
    assert result.max_abs_storage_balance_residual_kwh < 1e-10
    assert all(abs(row.storage_balance_residual_kwh) < 1e-10 for row in result.hours)


def test_hybrid_dispatch_with_sand_water_and_outage():
    battery = BatterySpec(4, 2, 2, initial_soc=.5)
    spec = HybridSystemSpec(battery, sand_capacity_kwh_th=3, sand_charge_kw_th=2,
        sand_discharge_kw_th=2, water_capacity_kwh_th=4, water_charge_kw_th=2,
        water_discharge_kw_th=2, grid_available=False)
    result = simulate_hybrid([4, 0], [1, 3], [0, 3], spec)
    assert result.unmet_electricity_kwh >= 0
    assert result.unmet_heat_kwh_th >= 0
    assert result.hours[0].water_charge_kwh_th > 0
    mixed = simulate_hybrid([4, 0], [1, 3], [0, 3], spec, grid_available=[True, False])
    assert mixed.unmet_electricity_kwh >= 0


def test_size_search_and_automation():
    result = optimize_storage_sizes([4, 0], [1, 2], [0, 1],
        battery_capacities_kwh=[2, 4], sand_capacities_kwh_th=[0, 2],
        water_capacities_kwh_th=[0, 2])
    assert result[0]["objective_score_eur"] <= result[-1]["objective_score_eur"]
    assert "water_heater_power_setpoint_kW" in automation_concept()["outputs"]


def test_water_tank_rejects_non_finite_inputs():
    tank = WaterTank(200, standing_loss_w_per_k=float("inf"))
    with pytest.raises(ValueError):
        simulate_water_tank([0], [0], tank)
    with pytest.raises(ValueError):
        simulate_water_tank([0], [0], WaterTank(200), timestep_hours=float("nan"))


def test_sand_geometry_rejects_non_finite_loss_parameters():
    geometry = SandGeometry(
        1000, 1600, 0.84, 500, 1.0, 2.0, float("nan"), 20, 400,
    )
    with pytest.raises(ValueError):
        geometry.validate()


def test_hybrid_simulation_rejects_non_finite_values():
    battery = BatterySpec(4, 2, 2)
    with pytest.raises(ValueError):
        HybridSystemSpec(battery, sand_capacity_kwh_th=float("nan")).validate()
    with pytest.raises(ValueError):
        simulate_hybrid([float("nan")], [0], [0], HybridSystemSpec(battery))



def test_water_tank_caps_standing_loss_at_available_stored_energy():
    tank = WaterTank(
        volume_litres=200,
        minimum_temperature_c=35,
        maximum_temperature_c=75,
        ambient_temperature_c=20,
        standing_loss_w_per_k=2,
        heater_power_kw=0,
        heat_exchanger_power_kw=0,
        initial_temperature_c=35.1,
    )
    result = simulate_water_tank([0], [0], tank)
    initial_energy = (
        tank.water_mass_kg * tank.specific_heat_kj_kg_k
        * (tank.initial_temperature_c - tank.minimum_temperature_c) / 3600
    )
    assert result.total_losses_kwh_th == pytest.approx(initial_energy)
    assert result.max_abs_storage_balance_residual_kwh < 1e-10
    assert result.hours[0].stored_energy_kwh_th == pytest.approx(0)
