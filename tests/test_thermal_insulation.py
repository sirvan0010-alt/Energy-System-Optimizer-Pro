import math

import pytest

from eso.sand_properties import SandThermalConductivityCurve
from eso.thermal_insulation import (
    calculate_sand_bed_cylindrical_heat_loss,
    CylindricalInsulationLayer,
    calculate_multilayer_cylindrical_heat_loss,
)


def test_single_layer_cylinder_matches_analytic_radial_resistance():
    radius = 0.5
    length = 2.0
    thickness = 0.1
    conductivity = 0.04
    h = 10.0
    layer = CylindricalInsulationLayer("mineral wool", thickness, conductivity)
    result = calculate_multilayer_cylindrical_heat_loss(
        radius, length, 300.0, 20.0, (layer,), h
    )
    r_cond = math.log((radius + thickness) / radius) / (
        2 * math.pi * length * conductivity
    )
    r_conv = 1 / (h * 2 * math.pi * (radius + thickness) * length)
    expected = 280.0 / (r_cond + r_conv)
    assert result.heat_loss_w == pytest.approx(expected)
    assert result.energy_balance_residual_w == pytest.approx(0.0, abs=1e-10)


def test_multilayer_cylinder_adds_series_resistances_and_monotonic_temperatures():
    layers = (
        CylindricalInsulationLayer("hot-face board", 0.05, 0.12),
        CylindricalInsulationLayer("mineral wool", 0.20, 0.045),
        CylindricalInsulationLayer("outer jacket", 0.003, 15.0),
    )
    result = calculate_multilayer_cylindrical_heat_loss(
        0.4, 1.8, 450.0, 20.0, layers, 8.0
    )
    assert result.heat_loss_w > 0
    assert len(result.layer_resistances_k_w) == 3
    assert all(
        a > b for a, b in zip(
            result.interface_temperatures_c,
            result.interface_temperatures_c[1:],
        )
    )
    assert result.outside_surface_temperature_c > 20.0
    assert result.energy_balance_residual_w == pytest.approx(0.0, abs=1e-9)


def test_multilayer_cylinder_rejects_invalid_geometry_and_layers():
    with pytest.raises(ValueError):
        calculate_multilayer_cylindrical_heat_loss(
            0.0, 2.0, 300.0, 20.0,
            (CylindricalInsulationLayer("bad", 0.1, 0.04),), 10.0
        )
    with pytest.raises(ValueError):
        CylindricalInsulationLayer("bad", 0.0, 0.04).validate()



def test_sand_bed_radial_loss_couples_temperature_dependent_zbs_and_insulation():
    curve = SandThermalConductivityCurve(
        material_name="Synthetic silica",
        material_grade="screening fixture",
        points_c_w_m_k=((300.0, 4.0), (800.0, 2.5)),
        source_title="Synthetic test data",
        source_reference="No measured material source",
        measurement_method="Assumed linear fixture",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Only for numerical tests.",
    )
    result = calculate_sand_bed_cylindrical_heat_loss(
        inner_radius_m=0.2,
        bed_outer_radius_m=0.4,
        cylinder_length_m=1.0,
        core_temperature_c=700.0,
        ambient_temperature_c=20.0,
        particle_conductivity_curve=curve,
        void_fraction=0.4,
        insulation_layers=(
            CylindricalInsulationLayer("mineral wool", 0.1, 0.05),
        ),
        outside_convection_coefficient_w_m2_k=10.0,
    )
    assert result.heat_loss_w > 0
    assert 300.0 <= result.bed_mean_temperature_c <= 800.0
    assert result.effective_bed_conductivity_w_m_k > 0
    assert result.insulation_result.energy_balance_residual_w == pytest.approx(
        0.0, abs=1e-8
    )
    assert result.bed_energy_balance_residual_w == pytest.approx(0.0, abs=1e-6)

    radiative_result = calculate_sand_bed_cylindrical_heat_loss(
        inner_radius_m=0.2,
        bed_outer_radius_m=0.4,
        cylinder_length_m=1.0,
        core_temperature_c=700.0,
        ambient_temperature_c=20.0,
        particle_conductivity_curve=curve,
        void_fraction=0.4,
        insulation_layers=(
            CylindricalInsulationLayer("mineral wool", 0.1, 0.05),
        ),
        outside_convection_coefficient_w_m2_k=10.0,
        radiation_gap_length_m=0.001,
        grain_emissivity=0.8,
        radiation_view_factor=0.8,
    )
    assert (
        radiative_result.effective_bed_conductivity_w_m_k
        > result.effective_bed_conductivity_w_m_k
    )


def test_sand_bed_radial_loss_rejects_uncovered_particle_temperature_range():
    curve = SandThermalConductivityCurve(
        material_name="Synthetic silica",
        material_grade="screening fixture",
        points_c_w_m_k=((750.0, 3.0), (850.0, 2.0)),
        source_title="Synthetic test data",
        source_reference="No measured material source",
        measurement_method="Assumed linear fixture",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Only for numerical tests.",
    )
    with pytest.raises(ValueError, match="does not cover"):
        calculate_sand_bed_cylindrical_heat_loss(
            0.2, 0.4, 1.0, 700.0, 20.0, curve, 0.4,
            (CylindricalInsulationLayer("wool", 0.1, 0.05),), 10.0
        )



def test_insulation_layer_can_use_temperature_dependent_conductivity_curve():
    curve = SandThermalConductivityCurve(
        material_name="Synthetic insulation",
        material_grade="screening fixture",
        points_c_w_m_k=((20.0, 0.04), (500.0, 0.08)),
        source_title="Synthetic test data",
        source_reference="No manufacturer measurement",
        measurement_method="Assumed linear fixture",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Only for numerical tests.",
    )
    variable_layer = CylindricalInsulationLayer(
        "temperature-dependent insulation",
        0.1,
        thermal_conductivity_curve=curve,
    )
    constant_layer = CylindricalInsulationLayer(
        "constant low conductivity insulation", 0.1, 0.04
    )
    variable_result = calculate_multilayer_cylindrical_heat_loss(
        0.5, 2.0, 300.0, 20.0, (variable_layer,), 10.0
    )
    constant_result = calculate_multilayer_cylindrical_heat_loss(
        0.5, 2.0, 300.0, 20.0, (constant_layer,), 10.0
    )
    assert variable_result.heat_loss_w > constant_result.heat_loss_w
    assert variable_result.energy_balance_residual_w == pytest.approx(
        0.0, abs=1e-8
    )
