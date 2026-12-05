import pytest

from eso.sand_battery import SandBedSpec, simulate_sand_bed


def test_axial_conduction_smooths_temperature_profile_and_conserves_energy():
    common = {
        "sand_mass_kg": 100.0,
        "bed_height_m": 1.0,
        "node_count": 8,
        "particle_diameter_m": 0.003,
        "initial_temperature_c": 100.0,
        "maximum_solid_temperature_c": 500.0,
        "air_solid_heat_transfer_w_m2_k": 100.0,
        "wall_u_value_w_m2_k": 0.0,
        "maximum_pressure_drop_pa": None,
    }
    no_axial = simulate_sand_bed(
        [450.0], [0.1],
        SandBedSpec(**common, axial_effective_conductivity_w_m_k=0.0),
        timestep_hours=0.05,
    )
    with_axial = simulate_sand_bed(
        [450.0], [0.1],
        SandBedSpec(**common, axial_effective_conductivity_w_m_k=0.5),
        timestep_hours=0.05,
    )
    profile_a = no_axial.final_solid_temperatures_c
    profile_b = with_axial.final_solid_temperatures_c
    gradient_a = max(profile_a) - min(profile_a)
    gradient_b = max(profile_b) - min(profile_b)
    assert gradient_b < gradient_a
    assert with_axial.steps[-1].stored_energy_kwh_th == pytest.approx(
        no_axial.steps[-1].stored_energy_kwh_th, abs=1e-8
    )
    assert with_axial.max_abs_energy_balance_residual_kwh < 1e-8



def test_dynamic_wakao_axial_model_is_evaluated_in_each_bed_step():
    spec = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        particle_diameter_m=0.003,
        initial_temperature_c=100.0,
        maximum_solid_temperature_c=500.0,
        air_solid_heat_transfer_w_m2_k=100.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
        axial_transport_model="wakao_kagei",
        solid_axial_conductivity_w_m_k=0.2,
    )
    result = simulate_sand_bed(
        [400.0], [0.1], spec, timestep_hours=0.01
    )
    assert result.max_abs_energy_balance_residual_kwh < 1e-8
    assert result.steps[0].air_heat_to_solid_kwh_th > 0
