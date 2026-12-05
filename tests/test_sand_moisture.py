import pytest

from eso.sand_moisture import (
    SandMoistureSpec,
    initial_moisture_state,
    simulate_moisture_step,
)


def test_moisture_heating_and_evaporation_energy_balance_closes():
    spec = SandMoistureSpec(
        dry_sand_mass_kg=100.0,
        initial_moisture_kg_per_kg_dry=0.01,
        initial_temperature_c=20.0,
        dry_sand_cp_kj_kg_k=0.84,
        maximum_vent_mass_flow_kg_s=0.01,
    )
    state = initial_moisture_state(spec)
    result = simulate_moisture_step(spec, state, 5.0, 1.0)
    assert result.vapor_generated_kg > 0
    assert result.state.liquid_water_kg < state.liquid_water_kg
    assert abs(result.energy_balance_residual_kwh) < 1e-10


def test_moisture_model_reports_vent_capacity_limit_without_inventing_pressure():
    spec = SandMoistureSpec(
        dry_sand_mass_kg=10.0,
        initial_moisture_kg_per_kg_dry=0.1,
        initial_temperature_c=100.0,
        dry_sand_cp_kj_kg_k=0.84,
        maximum_vent_mass_flow_kg_s=0.0,
    )
    result = simulate_moisture_step(
        spec, initial_moisture_state(spec), 1.0, 1.0
    )
    assert result.vapor_generated_kg == 0.0
    assert result.state.liquid_water_kg == pytest.approx(1.0)
    assert result.unused_heat_kwh_th == pytest.approx(1.0)
    assert result.status == "VENT_CAPACITY_LIMIT"
    assert abs(result.energy_balance_residual_kwh) < 1e-10
