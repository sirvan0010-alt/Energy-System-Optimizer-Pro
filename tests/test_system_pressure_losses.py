import pytest

from eso.fan_performance import (
    FanCurvePoint,
    FanPerformanceCurve,
    SystemPressureLoss,
    solve_sand_bed_fan_operating_point,
)
from eso.sand_battery import SandBedSpec


def test_component_pressure_loss_scales_with_square_of_volume_flow():
    duct = SystemPressureLoss("duct", 0.1, 120.0)
    assert duct.pressure_drop_at_flow(0.2) == pytest.approx(480.0)
    assert duct.pressure_drop_at_flow(0.05) == pytest.approx(30.0)


def test_component_pressure_losses_reduce_fan_operating_flow():
    fan = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.01, 1200.0, 0.35),
            FanCurvePoint(0.08, 800.0, 0.62),
            FanCurvePoint(0.16, 200.0, 0.55),
        ),
        source_reference="Synthetic test curve only",
        fan_model="Test fan",
    )
    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        particle_diameter_m=0.003,
    )
    base = solve_sand_bed_fan_operating_point(fan, bed, 100.0)
    loaded = solve_sand_bed_fan_operating_point(
        fan,
        bed,
        100.0,
        system_pressure_losses=(
            SystemPressureLoss("duct", 0.08, 250.0),
            SystemPressureLoss("filter", 0.08, 180.0),
        ),
    )
    assert base.status == loaded.status == "OK"
    assert loaded.volumetric_flow_m3_s < base.volumetric_flow_m3_s
    assert loaded.pressure_rise_pa == pytest.approx(
        loaded.system_pressure_drop_pa, abs=1e-7
    )


def test_component_pressure_loss_rejects_invalid_reference():
    with pytest.raises(ValueError):
        SystemPressureLoss("duct", 0.0, 100.0).validate()
