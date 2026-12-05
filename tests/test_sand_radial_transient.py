import pytest

from eso.sand_properties import SandThermalConductivityCurve
from eso.sand_radial_transient import (
    SandBedRadialWallSpec,
    simulate_sand_bed_with_radial_wall,
)
from eso.sand_battery import SandBedSpec
from eso.thermal_insulation import CylindricalInsulationLayer


def test_radial_resistance_is_recalculated_and_coupled_to_transient_bed_nodes():
    # Synthetic fixture is deliberately marked as assumed, not measured sand data.
    conductivity = SandThermalConductivityCurve(
        material_name="Synthetic quartz-like fixture",
        material_grade="unit test only",
        points_c_w_m_k=((20.0, 3.0), (500.0, 2.0)),
        source_title="Synthetic test fixture",
        source_reference="No measured material source",
        measurement_method="Assumed linear fixture",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Numerical integration test only; not a material property.",
    )
    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=4,
        particle_diameter_m=0.003,
        initial_temperature_c=300.0,
        maximum_solid_temperature_c=500.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
    )
    radial = SandBedRadialWallSpec(
        core_radius_m=0.02,
        particle_conductivity_curve=conductivity,
        insulation_layers=(
            CylindricalInsulationLayer("test insulation", 0.1, 0.05),
        ),
        outside_convection_coefficient_w_m2_k=10.0,
    )
    result = simulate_sand_bed_with_radial_wall(
        [20.0, 20.0], [0.0, 0.0], bed, radial, timestep_hours=0.1
    )
    assert result.total_wall_loss_kwh_th > 0
    assert max(result.final_solid_temperatures_c) < 300.0
    assert result.max_abs_energy_balance_residual_kwh < 1e-8
    assert any("RADIAL_WALL_MODEL" in warning for warning in result.warnings)
