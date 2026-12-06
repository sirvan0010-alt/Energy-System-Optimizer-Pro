from eso.fan_performance import FanCurvePoint, FanPerformanceCurve, SystemPressureLoss
from eso.sand_air_plant import SandAirPlantSpec
from eso.sand_battery import SandBedSpec


def test_sand_air_plant_accepts_component_pressure_loss_network():
    bed = SandBedSpec(sand_mass_kg=100.0, bed_height_m=1.0, node_count=8)
    fan = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.01, 1000.0, 0.5),
            FanCurvePoint(0.10, 100.0, 0.5),
        ),
        source_reference="synthetic test",
        fan_model="test",
    )
    spec = SandAirPlantSpec(
        bed=bed,
        fan_curve=fan,
        system_pressure_losses=(
            SystemPressureLoss("duct", 0.05, 100.0),
            SystemPressureLoss("filter", 0.05, 150.0),
        ),
    )
    spec.validate()
