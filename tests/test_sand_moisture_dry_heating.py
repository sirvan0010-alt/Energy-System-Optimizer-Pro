from eso.sand_moisture import (
    SandMoistureSpec,
    initial_moisture_state,
    simulate_moisture_step,
)


def test_dry_sand_can_continue_heating_above_boiling_point_across_steps():
    spec = SandMoistureSpec(
        dry_sand_mass_kg=10.0,
        initial_moisture_kg_per_kg_dry=0.0,
        initial_temperature_c=20.0,
        dry_sand_cp_kj_kg_k=0.84,
        maximum_vent_mass_flow_kg_s=0.0,
    )
    state = initial_moisture_state(spec)
    first = simulate_moisture_step(spec, state, 1.0, 1.0)
    assert first.state.sand_temperature_c > 100.0
    second = simulate_moisture_step(spec, first.state, 1.0, 1.0)
    assert second.state.sand_temperature_c == 500.0
    assert second.unused_heat_kwh_th > 0
    assert second.status == "MAXIMUM_SAND_TEMPERATURE_LIMIT"
    assert abs(second.energy_balance_residual_kwh) < 1e-10
