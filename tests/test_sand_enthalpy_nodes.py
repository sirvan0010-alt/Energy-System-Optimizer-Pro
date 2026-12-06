"""Regression tests for temperature-dependent enthalpy in every packed-bed node."""
import pytest

from eso.sand_battery import SandBedSpec, simulate_sand_bed
from eso.sand_properties import SandHeatCapacityCurve, constant_cp_screening_curve


def variable_curve():
    return SandHeatCapacityCurve(
        material_name="Synthetic silica test medium",
        material_grade="Unit-test only",
        points_c_kj_kg_k=((0.0, 0.70), (100.0, 0.80), (300.0, 1.00), (600.0, 1.20)),
        source_title="Synthetic test fixture",
        source_reference="No physical material claim",
        measurement_method="Analytical synthetic curve",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Used only to verify solver integration",
    )


def test_cp_curve_is_applied_to_each_node_and_energy_balance_closes():
    curve = variable_curve()
    spec = SandBedSpec(
        sand_mass_kg=200.0,
        bed_height_m=1.5,
        node_count=8,
        initial_temperature_c=100.0,
        ambient_temperature_c=20.0,
        maximum_solid_temperature_c=500.0,
        wall_u_value_w_m2_k=0.15,
        air_solid_heat_transfer_w_m2_k=35.0,
        heat_capacity_curve=curve,
    )
    result = simulate_sand_bed(
        [450.0, 100.0, 20.0],
        [0.08, 0.05, 0.03],
        spec,
        timestep_hours=0.05,
        flow_direction=[1, -1, -1],
    )
    assert len(result.final_solid_temperatures_c) == spec.node_count
    assert len({round(t, 6) for t in result.final_solid_temperatures_c}) > 1
    assert result.max_abs_energy_balance_residual_kwh < 1e-9
    assert result.total_wall_loss_kwh_th >= 0
    assert all(curve.minimum_temperature_c <= t <= curve.maximum_temperature_c
               for step in result.steps for t in step.solid_temperatures_c)


def test_constant_cp_curve_matches_legacy_constant_cp_solver():
    curve = constant_cp_screening_curve(0.84, 0.0, 600.0)
    common = {
        "sand_mass_kg": 120.0,
        "bed_height_m": 1.0,
        "node_count": 6,
        "initial_temperature_c": 80.0,
        "ambient_temperature_c": 20.0,
        "maximum_solid_temperature_c": 500.0,
        "wall_u_value_w_m2_k": 0.1,
        "air_solid_heat_transfer_w_m2_k": 30.0,
    }
    legacy = simulate_sand_bed([300.0, 20.0], [0.04, 0.04],
        SandBedSpec(**common, specific_heat_kj_kg_k=0.84), timestep_hours=0.02)
    enthalpy = simulate_sand_bed([300.0, 20.0], [0.04, 0.04],
        SandBedSpec(**common, specific_heat_kj_kg_k=0.84, heat_capacity_curve=curve),
        timestep_hours=0.02)
    assert enthalpy.final_solid_temperatures_c == pytest.approx(
        legacy.final_solid_temperatures_c, abs=1e-8
    )
    assert enthalpy.max_abs_energy_balance_residual_kwh < 1e-9


def test_cp_curve_must_cover_all_configured_solid_temperatures():
    curve = variable_curve()
    with pytest.raises(ValueError, match="cover maximum_solid_temperature_c"):
        SandBedSpec(
            sand_mass_kg=100.0,
            bed_height_m=1.0,
            initial_temperature_c=20.0,
            maximum_solid_temperature_c=700.0,
            allow_quartz_transition_override=True,
            heat_capacity_curve=curve,
        ).validate()

def test_ideal_capacity_uses_integrated_cp_curve_enthalpy():
    curve = variable_curve()
    spec = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        ambient_temperature_c=20.0,
        initial_temperature_c=20.0,
        maximum_solid_temperature_c=500.0,
        heat_capacity_curve=curve,
    )
    expected_kwh = 100.0 * (
        curve.specific_enthalpy_kj_kg(500.0)
        - curve.specific_enthalpy_kj_kg(20.0)
    ) / 3600.0
    legacy_constant_cp_kwh = (
        100.0 * spec.specific_heat_kj_kg_k * (500.0 - 20.0) / 3600.0
    )
    assert spec.ideal_sensible_capacity_kwh_th == pytest.approx(expected_kwh)
    assert spec.ideal_sensible_capacity_kwh_th != pytest.approx(legacy_constant_cp_kwh)

def test_air_inlet_temperature_is_not_limited_by_sand_cp_dataset():
    curve = variable_curve()
    spec = SandBedSpec(
        sand_mass_kg=200.0,
        bed_height_m=1.5,
        node_count=1,
        initial_temperature_c=100.0,
        ambient_temperature_c=20.0,
        maximum_solid_temperature_c=500.0,
        air_solid_heat_transfer_w_m2_k=1.0,
        heat_capacity_curve=curve,
    )
    result = simulate_sand_bed(
        [650.0], [0.001], spec, timestep_hours=0.0001
    )
    assert result.steps[0].air_outlet_temperature_c < 650.0
    assert result.final_solid_temperatures_c[0] < spec.maximum_solid_temperature_c
