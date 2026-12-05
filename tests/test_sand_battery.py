import pytest

from eso.sand_battery import (
    SandBedSpec,
    ergun_pressure_drop_pa,
    get_sand_material,
    simulate_sand_bed,
)


def test_pool_filter_material_preset_is_explicitly_screening_data():
    material = get_sand_material("pool_filter_0_4_0_8")
    assert material.particle_diameter_m == pytest.approx(0.0006)
    assert "screening assumptions" in material.note


def test_bed_geometry_and_ideal_capacity_are_consistent():
    spec = SandBedSpec(
        sand_mass_kg=1000,
        bed_height_m=2,
        maximum_solid_temperature_c=300,
    )
    assert spec.bulk_density_kg_m3 == pytest.approx(1590)
    assert spec.packed_volume_m3 == pytest.approx(1000 / 1590)
    assert spec.diameter_m > 0
    assert spec.ideal_sensible_capacity_kwh_th == pytest.approx(
        1000 * 0.84 * 280 / 3600
    )


def test_hot_air_charges_bed_and_cold_air_discharges_it():
    spec = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=10,
        initial_temperature_c=100,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    result = simulate_sand_bed(
        [300, 20], [0.05, 0.05], spec, timestep_hours=0.05
    )
    assert result.steps[0].air_heat_to_solid_kwh_th > 0
    assert result.steps[1].air_heat_to_solid_kwh_th < 0
    assert result.steps[0].air_outlet_temperature_c < 300
    assert result.steps[1].air_outlet_temperature_c > 20


def test_energy_balance_closes_for_air_exchange_and_wall_losses():
    spec = SandBedSpec(
        sand_mass_kg=500,
        bed_height_m=1.5,
        node_count=12,
        initial_temperature_c=250,
        ambient_temperature_c=20,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0.3,
    )
    result = simulate_sand_bed(
        [500, 100, 20], [0.04, 0.03, 0.02], spec,
        timestep_hours=0.02,
        ambient_temperature_c=[20, 15, 10],
    )
    assert result.max_abs_energy_balance_residual_kwh < 1e-10
    assert all(abs(row.energy_balance_residual_kwh) < 1e-10 for row in result.steps)


def test_pressure_drop_and_fan_power_are_reported():
    fine = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0006)
    coarse = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0035)
    assert ergun_pressure_drop_pa(0.05, fine) > ergun_pressure_drop_pa(0.05, coarse)
    result = simulate_sand_bed([300], [0.05], fine, timestep_hours=1)
    assert result.steps[0].fan_pressure_drop_pa > 0
    assert result.steps[0].fan_electric_power_kw > 0


def test_quartz_transition_warning_is_visible_above_550_c():
    spec = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        maximum_solid_temperature_c=800,
    )
    assert any("573" in warning for warning in spec.warnings)


def test_validation_rejects_nonphysical_inputs():
    with pytest.raises(ValueError):
        SandBedSpec(sand_mass_kg=100, bed_height_m=1, void_fraction=1).validate()
    with pytest.raises(ValueError):
        simulate_sand_bed([300], [-0.1], SandBedSpec(100, 1))
