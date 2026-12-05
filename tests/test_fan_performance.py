import pytest

from eso.fan_performance import (
    FanCurvePoint,
    FanPerformanceCurve,
    solve_sand_bed_fan_operating_point,
)
from eso.sand_battery import SandBedSpec


def curve():
    return FanPerformanceCurve(
        points=(
            FanCurvePoint(0.01, 1200.0, 0.35),
            FanCurvePoint(0.08, 800.0, 0.62),
            FanCurvePoint(0.16, 200.0, 0.55),
        ),
        source_reference="Synthetic test curve only",
        fan_model="Test fan",
    )


def test_fan_curve_interpolates_without_extrapolation():
    pressure, efficiency = curve().performance_at_flow(0.045)
    assert pressure == pytest.approx(1000.0)
    assert efficiency == pytest.approx(0.485)
    with pytest.raises(ValueError, match="outside"):
        curve().performance_at_flow(0.2)


def test_fan_operating_point_closes_fan_and_ergun_system_curves():
    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        particle_diameter_m=0.003,
    )
    result = solve_sand_bed_fan_operating_point(curve(), bed, 100.0)
    assert result.status == "OK"
    assert result.volumetric_flow_m3_s > 0
    assert result.mass_flow_kg_s > 0
    assert result.pressure_rise_pa == pytest.approx(
        result.system_pressure_drop_pa, abs=1e-7
    )
    assert result.electrical_power_kw > 0
    assert abs(result.pressure_residual_pa) < 1e-7


def test_fan_operating_point_can_include_other_system_losses():
    bed = SandBedSpec(
        sand_mass_kg=100.0, bed_height_m=1.0, node_count=8,
        particle_diameter_m=0.003,
    )
    base = solve_sand_bed_fan_operating_point(curve(), bed, 100.0)
    extra = solve_sand_bed_fan_operating_point(
        curve(), bed, 100.0, additional_system_pressure_drop_pa=200.0
    )
    assert extra.status == "OK"
    assert extra.volumetric_flow_m3_s < base.volumetric_flow_m3_s


def test_fan_curve_rejects_non_monotonic_pressure_and_invalid_efficiency():
    bad = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.01, 100.0, 0.5),
            FanCurvePoint(0.02, 200.0, 0.5),
        ),
        source_reference="test",
        fan_model="bad",
    )
    with pytest.raises(ValueError, match="non-increasing"):
        bad.validate()
