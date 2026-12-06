import pytest

from eso.sand_battery import (
    SandBedSpec,
    air_solid_heat_transfer_coefficient_w_m2_k,
    ergun_pressure_drop_pa,
    particle_reynolds_number,
    simulate_sand_bed,
)


def test_temperature_dependent_air_properties_change_packed_bed_transport():
    common = {
        "sand_mass_kg": 100.0,
        "bed_height_m": 1.0,
        "particle_diameter_m": 0.0014,
        "node_count": 8,
        "maximum_solid_temperature_c": 500.0,
    }
    constant = SandBedSpec(**common)
    variable = SandBedSpec(
        **common, use_temperature_dependent_air_properties=True
    )

    re_cold = particle_reynolds_number(
        0.05, variable, air_temperature_c=20.0
    )
    re_hot = particle_reynolds_number(
        0.05, variable, air_temperature_c=450.0
    )
    h_cold = air_solid_heat_transfer_coefficient_w_m2_k(
        0.05, variable, air_temperature_c=20.0
    )
    h_hot = air_solid_heat_transfer_coefficient_w_m2_k(
        0.05, variable, air_temperature_c=450.0
    )
    dp_constant = ergun_pressure_drop_pa(0.05, constant)
    dp_hot = ergun_pressure_drop_pa(
        0.05, variable, air_temperature_c=450.0
    )

    assert re_cold > re_hot
    assert h_cold > 0
    assert h_hot > 0
    assert dp_constant > 0
    assert dp_hot > 0
    assert dp_hot != pytest.approx(dp_constant)


def test_temperature_dependent_air_properties_keep_sand_energy_balance_closed():
    spec = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        initial_temperature_c=20.0,
        maximum_solid_temperature_c=500.0,
        wall_u_value_w_m2_k=0.0,
        use_temperature_dependent_air_properties=True,
    )
    result = simulate_sand_bed(
        [450.0, 350.0],
        [0.05, 0.05],
        spec,
        timestep_hours=0.01,
    )
    assert result.total_air_heat_to_solid_kwh_th > 0
    assert result.max_abs_energy_balance_residual_kwh < 1e-9
    assert not any("AIR_PROPERTY_TABLE_CLAMPED" in warning for warning in result.warnings)

    cold_result = simulate_sand_bed(
        [20.0], [0.05], spec, timestep_hours=0.01
    )
    assert any(
        "AIR_PROPERTY_TABLE_CLAMPED" in warning
        for warning in cold_result.warnings
    )


def test_temperature_dependent_air_model_rejects_temperature_above_source_range():
    spec = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=4,
        maximum_solid_temperature_c=500.0,
        use_temperature_dependent_air_properties=True,
    )
    with pytest.raises(ValueError, match="ends at 1200 K"):
        simulate_sand_bed([2000.0], [0.05], spec, timestep_hours=0.01)
