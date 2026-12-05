import math

import pytest

from eso.sand_battery import SandBedSpec
from eso.sand_heating import (
    ElectricAirHeaterSpec,
    EmbeddedTubeSpec,
    ProtectedDirectHeaterSpec,
    compare_sand_heating_architectures,
    get_heating_element_family,
    heat_air_electrically,
    simulate_electric_air_heated_sand_bed,
    simulate_embedded_tube_sand_bed,
    simulate_protected_direct_heater_sand_bed,
    size_cylindrical_element,
)
from eso.sand_properties import SandHeatCapacityCurve


def test_sic_element_catalogue_sizing_is_explicitly_a_surface_loading_estimate():
    family = get_heating_element_family("sic_globar_sg_sr")
    result = size_cylindrical_element(25, 1.0, 5.0, family, element_count=4)
    expected_area = math.pi * 2.5 * 100
    assert result.active_surface_area_cm2_per_element == pytest.approx(expected_area)
    assert result.total_active_surface_area_cm2 == pytest.approx(expected_area * 4)
    assert result.minimum_power_kw_per_element == pytest.approx(expected_area * 3 / 1000)
    assert result.maximum_power_kw_per_element == pytest.approx(expected_area * 8 / 1000)
    assert result.selected_power_kw_per_element == pytest.approx(expected_area * 5 / 1000)
    assert result.total_selected_power_kw == pytest.approx(expected_area * 5 * 4 / 1000)


def test_element_sizing_rejects_out_of_family_geometry_and_loading():
    family = get_heating_element_family("sic_globar_sg_sr")
    with pytest.raises(ValueError):
        size_cylindrical_element(8, 1.0, 5.0, family)
    with pytest.raises(ValueError):
        size_cylindrical_element(25, 1.0, 9.0, family)


def test_electric_air_heater_calculates_temperature_rise_and_caps_power():
    spec = ElectricAirHeaterSpec(
        rated_electrical_power_kw=10,
        efficiency=0.98,
        maximum_outlet_air_temperature_c=500,
        pressure_drop_pa=250,
        supply_voltage_v=400,
        phase_count=3,
    )
    result = heat_air_electrically(100, 0.1, 5, spec)
    assert spec.rated_current_a == pytest.approx(10_000 / (math.sqrt(3) * 400))
    assert result.actual_electrical_power_kw == pytest.approx(5)
    assert result.delivered_heat_kw_th == pytest.approx(4.9)
    assert result.outlet_air_temperature_c > 100
    assert result.fan_electric_power_kw > 0

    capped = heat_air_electrically(490, 0.1, 10, spec)
    assert capped.outlet_air_temperature_c == pytest.approx(500)
    assert capped.actual_electrical_power_kw < 10
    assert capped.unmet_heat_kw_th > 0

    above_rated = heat_air_electrically(100, 0.1, 20, spec)
    assert above_rated.actual_electrical_power_kw == pytest.approx(10)
    assert above_rated.unmet_heat_kw_th == pytest.approx(9.8)


def test_electric_air_heater_couples_to_packed_bed_and_accounts_energy():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=8,
        initial_temperature_c=50,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    heater = ElectricAirHeaterSpec(
        rated_electrical_power_kw=8,
        maximum_outlet_air_temperature_c=450,
        pressure_drop_pa=150,
        manifold_pressure_drop_pa=80,
        external_heat_exchanger_pressure_drop_pa=120,
    )
    result = simulate_electric_air_heated_sand_bed(
        [20, 20], [0.05, 0.05], [4, 4], bed, heater,
        timestep_hours=0.02,
    )
    assert result.total_heater_electricity_kwh == pytest.approx(0.16)
    assert result.bed.total_air_heat_to_solid_kwh_th > 0
    assert result.total_fan_pressure_drop_pa[0] == pytest.approx(
        result.bed.steps[0].fan_pressure_drop_pa + 350
    )
    assert result.total_auxiliary_fan_electricity_kwh > 0


def test_embedded_tube_exchanger_heats_sand_and_closes_energy_balance():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=10,
        initial_temperature_c=50,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025,
        tube_inner_diameter_m=0.021,
        total_tube_length_m=30,
        overall_heat_transfer_w_m2_k=30,
        fluid_density_kg_m3=1.2,
        fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
        manifold_pressure_drop_pa=100,
        external_heat_exchanger_pressure_drop_pa=50,
    )
    result = simulate_embedded_tube_sand_bed(
        [350], [0.05], bed, tube, timestep_hours=0.02
    )
    step = result.steps[0]
    assert step.heat_to_sand_kwh_th > 0
    assert step.fluid_outlet_temperature_c < 350
    assert step.pressure_drop_pa > 0
    assert step.auxiliary_electric_power_kw > 0
    assert step.status == "OK"
    assert result.max_abs_energy_balance_residual_kwh < 1e-10


def test_embedded_tube_reverse_flow_can_discharge_sand_to_cooler_fluid():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=8,
        initial_temperature_c=300,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025,
        tube_inner_diameter_m=0.021,
        total_tube_length_m=20,
        overall_heat_transfer_w_m2_k=20,
        fluid_density_kg_m3=1.2,
        fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
    )
    result = simulate_embedded_tube_sand_bed(
        [30], [0.04], bed, tube, timestep_hours=0.01, flow_direction=[-1]
    )
    assert result.steps[0].heat_to_sand_kwh_th < 0
    assert result.steps[0].fluid_outlet_temperature_c > 30
    assert result.max_abs_energy_balance_residual_kwh < 1e-10


def test_embedded_tube_geometry_and_flow_validation():
    bed = SandBedSpec(sand_mass_kg=100, bed_height_m=1)
    bad_tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.02,
        tube_inner_diameter_m=0.02,
        total_tube_length_m=20,
        overall_heat_transfer_w_m2_k=20,
        fluid_density_kg_m3=1.2,
        fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
    )
    with pytest.raises(ValueError):
        simulate_embedded_tube_sand_bed([100], [0.1], bed, bad_tube)


def test_protected_direct_heater_charges_sand_with_power_and_sheath_limits():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=10,
        initial_temperature_c=50,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    heater = ProtectedDirectHeaterSpec(
        rated_electrical_power_kw=6,
        number_of_elements=3,
        heat_transfer_area_per_element_m2=0.15,
        overall_heat_transfer_w_m2_k=80,
        maximum_sheath_temperature_c=650,
    )
    from eso.sand_heating import simulate_protected_direct_heater_sand_bed

    result = simulate_protected_direct_heater_sand_bed(
        [4, 8], bed, heater, timestep_hours=0.02
    )
    assert result.steps[0].delivered_heat_kw_th > 0
    assert result.steps[1].actual_electrical_power_kw <= 6
    assert result.total_electrical_energy_kwh <= 0.24
    assert result.max_abs_energy_balance_residual_kwh < 1e-10


def test_three_architectures_can_be_run_from_same_initial_sand_state():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=8,
        initial_temperature_c=50,
        maximum_solid_temperature_c=500,
        wall_u_value_w_m2_k=0,
    )
    direct = ProtectedDirectHeaterSpec(
        rated_electrical_power_kw=5,
        number_of_elements=2,
        heat_transfer_area_per_element_m2=0.2,
        overall_heat_transfer_w_m2_k=60,
        maximum_sheath_temperature_c=600,
    )
    air = ElectricAirHeaterSpec(
        rated_electrical_power_kw=5,
        maximum_outlet_air_temperature_c=450,
    )
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025,
        tube_inner_diameter_m=0.021,
        total_tube_length_m=20,
        overall_heat_transfer_w_m2_k=25,
        fluid_density_kg_m3=1.2,
        fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
    )
    result = compare_sand_heating_architectures(
        [3], [20], [0.05], [350], [0.04], bed, direct, air, tube,
        timestep_hours=0.01,
    )
    assert result.protected_direct.steps[0].delivered_heat_kw_th > 0
    assert result.electric_hot_air.bed.total_air_heat_to_solid_kwh_th > 0
    assert result.embedded_tube.total_heat_to_sand_kwh_th > 0



def test_electric_air_heater_fails_safe_when_airflow_is_zero():
    heater = ElectricAirHeaterSpec(
        rated_electrical_power_kw=6,
        maximum_outlet_air_temperature_c=500,
    )
    result = heat_air_electrically(100, 0.0, 4.0, heater)
    assert result.status == "NO_FLOW_HEATER_INHIBITED"
    assert result.actual_electrical_power_kw == 0
    assert result.delivered_heat_kw_th == 0
    assert result.unmet_heat_kw_th == pytest.approx(4.0 * heater.efficiency)
    assert result.fan_electric_power_kw == 0


def test_electric_hot_air_simulation_accepts_idle_steps_and_inhibits_heater():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=8,
        initial_temperature_c=100,
        maximum_solid_temperature_c=500,
    )
    heater = ElectricAirHeaterSpec(
        rated_electrical_power_kw=6,
        maximum_outlet_air_temperature_c=450,
    )
    result = simulate_electric_air_heated_sand_bed(
        [20, 20],
        [0.0, 0.0],
        [4.0, 0.0],
        bed,
        heater,
        timestep_hours=1.0,
    )
    assert all(step.status == "NO_FLOW_HEATER_INHIBITED" for step in result.heater_steps)
    assert result.total_heater_electricity_kwh == 0
    assert all(step.air_heat_to_solid_kwh_th == 0 for step in result.bed.steps)


def test_embedded_tube_coarse_timestep_cannot_overshoot_fluid_temperature():
    bed = SandBedSpec(
        sand_mass_kg=100,
        bed_height_m=1,
        node_count=1,
        initial_temperature_c=20,
        maximum_solid_temperature_c=600, allow_quartz_transition_override=True,
        wall_u_value_w_m2_k=0,
    )
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025,
        tube_inner_diameter_m=0.021,
        total_tube_length_m=30,
        overall_heat_transfer_w_m2_k=500,
        fluid_density_kg_m3=1.2,
        fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
    )
    result = simulate_embedded_tube_sand_bed(
        [500], [0.1], bed, tube, timestep_hours=1.0
    )
    step = result.steps[0]
    assert 20 <= step.sand_temperatures_c[0] <= 500
    assert 20 <= step.fluid_outlet_temperature_c <= 500
    assert abs(step.energy_balance_residual_kwh) < 1e-9



def test_protected_direct_heater_long_step_respects_hottest_node_sheath_limit():
    bed = SandBedSpec(
        sand_mass_kg=10,
        bed_height_m=0.5,
        node_count=10,
        initial_temperature_c=100,
        maximum_solid_temperature_c=700,
        allow_quartz_transition_override=True,
        wall_u_value_w_m2_k=0,
    )
    heater = ProtectedDirectHeaterSpec(
        rated_electrical_power_kw=100,
        number_of_elements=4,
        heat_transfer_area_per_element_m2=0.5,
        overall_heat_transfer_w_m2_k=10000,
        maximum_sheath_temperature_c=650,
    )
    result = simulate_protected_direct_heater_sand_bed(
        [100], bed, heater, timestep_hours=1.0
    )
    assert max(result.final_sand_temperatures_c) <= 650 + 1e-8
    assert result.steps[0].actual_electrical_power_kw < 100


def test_protected_direct_heater_uses_variable_cp_enthalpy_and_closes_balance():
    curve = SandHeatCapacityCurve(
        material_name="Synthetic test sand", material_grade="test",
        points_c_kj_kg_k=((20.0, 0.8), (250.0, 1.0), (500.0, 1.2)),
        source_title="Synthetic analytical fixture", source_reference="test-only",
        measurement_method="synthetic", data_quality="ASSUMED_SCREENING",
        uncertainty_note="Not material data.",
    )
    bed = SandBedSpec(
        sand_mass_kg=100, bed_height_m=1, node_count=4,
        initial_temperature_c=50, maximum_solid_temperature_c=450,
        heat_capacity_curve=curve, wall_u_value_w_m2_k=0,
    )
    heater = ProtectedDirectHeaterSpec(
        rated_electrical_power_kw=10, number_of_elements=2,
        heat_transfer_area_per_element_m2=0.5,
        overall_heat_transfer_w_m2_k=500, maximum_sheath_temperature_c=400,
    )
    result = simulate_protected_direct_heater_sand_bed(
        [10.0], bed, heater, timestep_hours=0.05
    )
    step = result.steps[0]
    stored = sum(
        (100 / 4) * (
            curve.specific_enthalpy_kj_kg(temp)
            - curve.specific_enthalpy_kj_kg(20.0)
        ) / 3600.0
        for temp in step.sand_temperatures_c
    )
    assert max(step.sand_temperatures_c) <= 400.0 + 1e-8
    assert step.stored_energy_kwh_th == pytest.approx(stored)
    assert abs(step.energy_balance_residual_kwh) < 1e-9


def test_embedded_tube_uses_variable_cp_enthalpy_and_closes_balance():
    curve = SandHeatCapacityCurve(
        material_name="Synthetic test sand", material_grade="test",
        points_c_kj_kg_k=((20.0, 0.8), (250.0, 1.0), (500.0, 1.2)),
        source_title="Synthetic analytical fixture", source_reference="test-only",
        measurement_method="synthetic", data_quality="ASSUMED_SCREENING",
        uncertainty_note="Not material data.",
    )
    bed = SandBedSpec(
        sand_mass_kg=100, bed_height_m=1, node_count=5,
        initial_temperature_c=50, maximum_solid_temperature_c=450,
        heat_capacity_curve=curve, wall_u_value_w_m2_k=1.5,
    )
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025, tube_inner_diameter_m=0.021,
        total_tube_length_m=30, overall_heat_transfer_w_m2_k=100,
        fluid_density_kg_m3=1.2, fluid_specific_heat_j_kg_k=1005,
        fluid_dynamic_viscosity_pa_s=1.81e-5,
    )
    result = simulate_embedded_tube_sand_bed(
        [350.0], [0.05], bed, tube, timestep_hours=0.02
    )
    step = result.steps[0]
    stored = sum(
        (100 / 5) * (
            curve.specific_enthalpy_kj_kg(temp)
            - curve.specific_enthalpy_kj_kg(20.0)
        ) / 3600.0
        for temp in step.sand_temperatures_c
    )
    stored -= (100 / 5) * (
        curve.specific_enthalpy_kj_kg(50.0)
        - curve.specific_enthalpy_kj_kg(20.0)
    ) / 3600.0 * 5
    assert step.heat_to_sand_kwh_th > 0
    assert step.sand_temperatures_c != (50.0,) * 5
    assert step.wall_loss_kwh_th > 0
    assert stored == pytest.approx(
        step.heat_to_sand_kwh_th - step.wall_loss_kwh_th, abs=1e-8
    )
    assert abs(step.energy_balance_residual_kwh) < 1e-9



def test_electric_air_heater_uses_temperature_dependent_air_properties():
    from eso.sand_heating import (
        ElectricAirHeaterSpec,
        simulate_electric_air_heated_sand_bed,
    )

    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        maximum_solid_temperature_c=500.0,
        use_temperature_dependent_air_properties=True,
    )
    heater = ElectricAirHeaterSpec(
        rated_electrical_power_kw=5.0,
        maximum_outlet_air_temperature_c=600.0,
        pressure_drop_pa=1000.0,
    )
    result = simulate_electric_air_heated_sand_bed(
        [100.0], [0.05], [5.0], bed, heater, timestep_hours=0.01
    )
    step = result.heater_steps[0]
    assert step.outlet_air_temperature_c > 100.0
    assert step.delivered_heat_kw_th > 0.0
    assert step.fan_electric_power_kw > 0.0
    assert step.status == "OK"
    assert result.bed.max_abs_energy_balance_residual_kwh < 1e-8

    from eso.air_properties import air_properties_at_temperature

    mean_system_temperature_c = 0.5 * (
        100.0 + result.bed.steps[0].air_outlet_temperature_c
    )
    density = air_properties_at_temperature(
        mean_system_temperature_c + 273.15,
        allow_temperature_clamp=True,
    ).density_kg_m3
    expected_fan_energy = (
        result.total_fan_pressure_drop_pa[0]
        * (0.05 / density)
        / heater.fan_efficiency
        / 1000.0
        * 0.01
    )
    assert result.total_auxiliary_fan_electricity_kwh == pytest.approx(
        expected_fan_energy
    )
