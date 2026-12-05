import math

import pytest

from eso.sand_battery import (
    SandBedSpec,
    air_solid_heat_transfer_coefficient_w_m2_k,
    ergun_pressure_drop_pa,
    get_sand_material,
    particle_reynolds_number,
    simulate_sand_bed,
)


def test_pool_filter_material_preset_is_explicitly_screening_data():
    material = get_sand_material("pool_filter_0_4_0_8")
    assert material.particle_diameter_m == pytest.approx(0.0006)
    assert "screening assumptions" in material.note


def test_bed_geometry_and_ideal_capacity_are_consistent():
    spec = SandBedSpec(sand_mass_kg=1000, bed_height_m=2, maximum_solid_temperature_c=300)
    assert spec.bulk_density_kg_m3 == pytest.approx(1590)
    assert spec.packed_volume_m3 == pytest.approx(1000 / 1590)
    assert spec.diameter_m > 0
    assert spec.ideal_sensible_capacity_kwh_th == pytest.approx(1000 * 0.84 * 280 / 3600)


def test_hot_air_charges_and_cold_air_discharges_with_reversed_flow():
    spec = SandBedSpec(sand_mass_kg=100, bed_height_m=1, node_count=10,
        initial_temperature_c=100, maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0, air_solid_heat_transfer_w_m2_k=35)
    result = simulate_sand_bed([300, 20], [0.05, 0.05], spec,
        timestep_hours=0.05, flow_direction=[1, -1])
    assert result.steps[0].air_heat_to_solid_kwh_th > 0
    assert result.steps[1].air_heat_to_solid_kwh_th < 0
    assert result.steps[0].air_outlet_temperature_c < 300
    assert result.steps[1].air_outlet_temperature_c > 20
    assert result.steps[1].solid_temperatures_c[-1] < result.steps[1].solid_temperatures_c[0]


def test_energy_balance_closes_with_air_exchange_and_wall_losses():
    spec = SandBedSpec(sand_mass_kg=500, bed_height_m=1.5, node_count=12,
        initial_temperature_c=250, ambient_temperature_c=20,
        maximum_solid_temperature_c=500, wall_u_value_w_m2_k=0.3,
        air_solid_heat_transfer_w_m2_k=35)
    result = simulate_sand_bed([500, 100, 20], [0.04, 0.03, 0.02], spec,
        timestep_hours=0.02, ambient_temperature_c=[20, 15, 10])
    assert result.max_abs_energy_balance_residual_kwh < 1e-10
    assert all(abs(row.energy_balance_residual_kwh) < 1e-10 for row in result.steps)


def test_wall_cooling_is_stable_for_long_time_steps_and_matches_exact_solution():
    spec = SandBedSpec(sand_mass_kg=100, bed_height_m=1, node_count=1,
        initial_temperature_c=500, maximum_solid_temperature_c=800, allow_quartz_transition_override=True, wall_u_value_w_m2_k=2)
    result = simulate_sand_bed([20], [0], spec, timestep_hours=100)
    capacity_j_k = 100 * 840
    ua = spec.wall_u_value_w_m2_k * spec.external_area_m2
    expected = 20 + 480 * math.exp(-ua * 100 * 3600 / capacity_j_k)
    assert result.final_solid_temperatures_c[0] == pytest.approx(expected)
    assert result.final_solid_temperatures_c[0] >= 20


def test_ergun_pressure_drop_and_fan_power_penalize_finer_particles():
    fine = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0006)
    coarse = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0035)
    assert ergun_pressure_drop_pa(0.05, fine) > ergun_pressure_drop_pa(0.05, coarse)
    fine_with_explicit_h = SandBedSpec(
        sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0006,
        air_solid_heat_transfer_w_m2_k=35,
    )
    result = simulate_sand_bed([300], [0.05], fine_with_explicit_h, timestep_hours=1)
    assert result.steps[0].fan_pressure_drop_pa > 0
    assert result.steps[0].fan_electric_power_kw > 0
    assert result.steps[0].status == "PRESSURE_DROP_EXCESSIVE"
    assert any("PRESSURE_DROP_EXCESSIVE" in warning for warning in result.warnings)
    assert result.total_fan_electricity_kwh > 0


def test_auto_heat_transfer_correlation_responds_to_flow_and_grain_size():
    fine = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0006)
    coarse = SandBedSpec(sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0035)
    h_fine = air_solid_heat_transfer_coefficient_w_m2_k(0.10, fine)
    h_coarse = air_solid_heat_transfer_coefficient_w_m2_k(0.05, coarse)
    h_high_flow = air_solid_heat_transfer_coefficient_w_m2_k(0.10, coarse)
    assert h_fine > h_coarse
    assert h_high_flow > h_coarse


def test_time_step_convergence_against_one_node_analytical_schumann_limit():
    spec = SandBedSpec(sand_mass_kg=20, bed_height_m=1, node_count=1,
        initial_temperature_c=100, maximum_solid_temperature_c=500, wall_u_value_w_m2_k=0)
    flow, inlet, duration = 0.01, 300.0, 1.0
    c_dot = flow * spec.air_specific_heat_j_kg_k
    h = air_solid_heat_transfer_coefficient_w_m2_k(flow, spec)
    area = 6 * (spec.sand_mass_kg / spec.particle_density_kg_m3) / spec.particle_diameter_m
    ua = h * area
    conductance = c_dot * (1 - math.exp(-ua / c_dot))
    capacity_j_k = spec.sand_mass_kg * spec.specific_heat_kj_kg_k * 1000
    expected = inlet + (100 - inlet) * math.exp(-conductance * duration * 3600 / capacity_j_k)
    errors = []
    for dt in (0.10, 0.025, 0.005):
        count = round(duration / dt)
        result = simulate_sand_bed([inlet] * count, [flow] * count, spec, timestep_hours=dt)
        errors.append(abs(result.final_solid_temperatures_c[0] - expected))
    assert errors[2] < errors[1] < errors[0]
    assert errors[2] / abs(expected - 100) < 0.01


def test_node_count_sensitivity_converges_and_energy_is_conserved():
    base = {
        "sand_mass_kg": 300,
        "bed_height_m": 1.5,
        "initial_temperature_c": 100,
        "maximum_solid_temperature_c": 500,
        "wall_u_value_w_m2_k": 0,
        "particle_diameter_m": 0.01,
        "air_solid_heat_transfer_w_m2_k": 10,
    }
    stored_energies = []
    for nodes in (10, 20, 40, 80):
        result = simulate_sand_bed(
            [450] * 20,
            [0.5] * 20,
            SandBedSpec(**base, node_count=nodes),
            timestep_hours=0.05,
        )
        stored_energies.append(result.steps[-1].stored_energy_kwh_th)
        assert result.max_abs_energy_balance_residual_kwh < 1e-9
        assert all(math.isfinite(value) for value in result.final_solid_temperatures_c)
    coarse_error = abs(stored_energies[2] - stored_energies[1])
    fine_error = abs(stored_energies[3] - stored_energies[2])
    assert fine_error < coarse_error


def test_quartz_transition_warning_and_overtemperature_status():
    spec = SandBedSpec(sand_mass_kg=100, bed_height_m=1, node_count=5,
        initial_temperature_c=500, maximum_solid_temperature_c=800, allow_quartz_transition_override=True, wall_u_value_w_m2_k=0)
    assert any("573" in warning for warning in spec.warnings)
    result = simulate_sand_bed([1200], [0.1], spec, timestep_hours=1)
    assert result.steps[0].status == "OVER_TEMPERATURE"


def test_validation_rejects_nonphysical_inputs():
    with pytest.raises(ValueError):
        SandBedSpec(sand_mass_kg=100, bed_height_m=1, void_fraction=1).validate()
    with pytest.raises(ValueError):
        simulate_sand_bed([300], [-0.1], SandBedSpec(100, 1))
    with pytest.raises(ValueError):
        simulate_sand_bed([300], [0.1], SandBedSpec(100, 1), flow_direction=[0])


def test_equal_mass_and_temperature_range_have_same_ideal_capacity_for_all_grain_sizes():
    capacities = []
    for diameter in (0.0006, 0.0014, 0.0035):
        spec = SandBedSpec(
            sand_mass_kg=500,
            bed_height_m=2,
            particle_diameter_m=diameter,
            maximum_solid_temperature_c=500,
        )
        capacities.append(spec.ideal_sensible_capacity_kwh_th)
    assert max(capacities) - min(capacities) < 1e-12


def test_better_insulation_reduces_idle_thermal_loss():
    common = {
        "sand_mass_kg": 500,
        "bed_height_m": 2,
        "node_count": 10,
        "initial_temperature_c": 500,
        "maximum_solid_temperature_c": 800,
        "allow_quartz_transition_override": True,
    }
    insulated = simulate_sand_bed(
        [20] * 24,
        [0] * 24,
        SandBedSpec(**common, wall_u_value_w_m2_k=0.1),
        timestep_hours=1,
    )
    poorly_insulated = simulate_sand_bed(
        [20] * 24,
        [0] * 24,
        SandBedSpec(**common, wall_u_value_w_m2_k=1.0),
        timestep_hours=1,
    )
    assert insulated.total_wall_loss_kwh_th < poorly_insulated.total_wall_loss_kwh_th
    assert insulated.final_solid_temperatures_c[0] > poorly_insulated.final_solid_temperatures_c[0]


def test_low_reynolds_extrapolation_is_reported_to_user():
    spec = SandBedSpec(
        sand_mass_kg=500,
        bed_height_m=2,
        particle_diameter_m=0.0006,
    )
    assert particle_reynolds_number(0.05, spec) < 15
    with pytest.raises(ValueError, match="outside its stated particle-Re range"):
        air_solid_heat_transfer_coefficient_w_m2_k(0.05, spec)
    explicit_h = SandBedSpec(
        sand_mass_kg=500,
        bed_height_m=2,
        particle_diameter_m=0.0006,
        air_solid_heat_transfer_w_m2_k=35,
    )
    result = simulate_sand_bed([300], [0.05], explicit_h, timestep_hours=0.1)
    assert result.steps[0].air_outlet_temperature_c < 300



def test_coarse_timestep_air_exchange_cannot_overshoot_inlet_temperature():
    spec = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=1,
        initial_temperature_c=20,
        maximum_solid_temperature_c=600, allow_quartz_transition_override=True,
        wall_u_value_w_m2_k=0,
        air_solid_heat_transfer_w_m2_k=500,
    )
    result = simulate_sand_bed(
        [500],
        [0.1],
        spec,
        timestep_hours=1.0,
    )
    step = result.steps[0]
    assert 20 <= step.solid_temperatures_c[0] <= 500
    assert 20 <= step.air_outlet_temperature_c <= 500
    assert abs(step.energy_balance_residual_kwh) < 1e-9


def test_coarse_timestep_discharge_cannot_cool_sand_below_inlet_temperature():
    spec = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=1,
        initial_temperature_c=500,
        maximum_solid_temperature_c=600, allow_quartz_transition_override=True,
        wall_u_value_w_m2_k=0,
        air_solid_heat_transfer_w_m2_k=500,
    )
    result = simulate_sand_bed(
        [20],
        [0.1],
        spec,
        timestep_hours=1.0,
        flow_direction=[-1],
    )
    step = result.steps[0]
    assert 20 <= step.solid_temperatures_c[0] <= 500
    assert 20 <= step.air_outlet_temperature_c <= 500
    assert abs(step.energy_balance_residual_kwh) < 1e-9



def test_quartz_transition_risk_requires_explicit_override():
    with pytest.raises(ValueError, match="alpha-beta transition risk zone"):
        SandBedSpec(
            sand_mass_kg=100,
            bed_height_m=1,
            maximum_solid_temperature_c=600,
        ).validate()
    reviewed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        maximum_solid_temperature_c=600,
        allow_quartz_transition_override=True,
    )
    reviewed.validate()
    assert any("573" in warning for warning in reviewed.warnings)



def test_non_spherical_particles_increase_ergun_pressure_drop():
    spherical = SandBedSpec(
        sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0014,
        particle_sphericity=1.0,
    )
    irregular = SandBedSpec(
        sand_mass_kg=500, bed_height_m=2, particle_diameter_m=0.0014,
        particle_sphericity=0.7,
    )
    assert ergun_pressure_drop_pa(0.05, irregular) > ergun_pressure_drop_pa(0.05, spherical)



def test_audit_reference_case_20_nodes_one_hour_cannot_exceed_500c_inlet():
    spec = SandBedSpec(
        sand_mass_kg=893,
        bed_height_m=1.5,
        node_count=20,
        initial_temperature_c=20,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
        air_solid_heat_transfer_w_m2_k=500,
    )
    result = simulate_sand_bed(
        [500],
        [0.0332],
        spec,
        timestep_hours=1.0,
    )
    assert max(result.final_solid_temperatures_c) <= 500
    assert min(result.final_solid_temperatures_c) >= 20
    assert 20 <= result.steps[0].air_outlet_temperature_c <= 500
    assert abs(result.max_abs_energy_balance_residual_kwh) < 1e-8


def test_ergun_sphericity_matches_both_viscous_and_inertial_corrections():
    spec = SandBedSpec(
        sand_mass_kg=500,
        bed_height_m=2,
        particle_diameter_m=0.0014,
        particle_sphericity=0.7,
    )
    flow = 0.05
    velocity = flow / (spec.air_density_kg_m3 * spec.cross_section_area_m2)
    epsilon = spec.void_fraction
    diameter = spec.particle_diameter_m
    viscous = (
        150.0 * spec.air_dynamic_viscosity_pa_s * (1.0 - epsilon) ** 2
        / (epsilon**3 * diameter**2 * spec.particle_sphericity**2)
        * velocity
    )
    inertial = (
        1.75 * spec.air_density_kg_m3 * (1.0 - epsilon)
        / (epsilon**3 * diameter * spec.particle_sphericity)
        * velocity**2
    )
    expected = (viscous + inertial) * spec.bed_height_m
    assert ergun_pressure_drop_pa(flow, spec) == pytest.approx(expected)


def test_low_re_interval_is_flagged_without_aborting_chronological_simulation():
    spec = SandBedSpec(
        sand_mass_kg=500,
        bed_height_m=2,
        particle_diameter_m=0.0014,
        node_count=10,
        initial_temperature_c=100,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
        maximum_pressure_drop_pa=100_000.0,
    )
    result = simulate_sand_bed(
        [300.0, 300.0],
        [0.02, 0.12],
        spec,
        timestep_hours=1.0,
    )
    low_re_step, in_range_step = result.steps
    assert low_re_step.status == "OUT_OF_MODEL_RANGE"
    assert low_re_step.air_outlet_temperature_c == pytest.approx(300.0)
    assert low_re_step.air_heat_to_solid_kwh_th == pytest.approx(0.0)
    assert in_range_step.status == "OK"
    assert in_range_step.air_heat_to_solid_kwh_th > 0
    assert result.air_solid_exchange_complete is False
    assert result.out_of_model_range_step_indices == (0,)
    assert any("OUT_OF_MODEL_RANGE" in warning for warning in result.warnings)


def test_particle_reynolds_definition_is_superficial_and_excludes_sphericity():
    spherical = SandBedSpec(
        sand_mass_kg=500, bed_height_m=2,
        particle_diameter_m=0.0014, particle_sphericity=1.0,
    )
    irregular = SandBedSpec(
        sand_mass_kg=500, bed_height_m=2,
        particle_diameter_m=0.0014, particle_sphericity=0.7,
    )
    assert particle_reynolds_number(0.12, spherical) == pytest.approx(
        particle_reynolds_number(0.12, irregular)
    )


def test_outlet_temperature_spatial_resolution_is_checked_across_node_counts():
    base = {
        "sand_mass_kg": 300,
        "bed_height_m": 1.5,
        "initial_temperature_c": 100,
        "maximum_solid_temperature_c": 500,
        "wall_u_value_w_m2_k": 0,
        "particle_diameter_m": 0.01,
        "air_solid_heat_transfer_w_m2_k": 10,
    }
    outlet_temperatures = []
    for nodes in (10, 20, 40, 80):
        result = simulate_sand_bed(
            [450.0] * 20,
            [0.5] * 20,
            SandBedSpec(**base, node_count=nodes),
            timestep_hours=0.05,
        )
        outlet_temperatures.append(result.steps[-1].air_outlet_temperature_c)
    coarse_resolution_change = abs(outlet_temperatures[1] - outlet_temperatures[0])
    finer_resolution_change = abs(outlet_temperatures[2] - outlet_temperatures[1])
    finest_resolution_change = abs(outlet_temperatures[3] - outlet_temperatures[2])
    assert all(math.isfinite(value) for value in outlet_temperatures)
    assert finer_resolution_change < coarse_resolution_change
    assert finest_resolution_change < finer_resolution_change



def test_node_count_supports_two_thousand_cells_for_convergence_studies():
    spec = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=2000,
    )
    spec.validate()
