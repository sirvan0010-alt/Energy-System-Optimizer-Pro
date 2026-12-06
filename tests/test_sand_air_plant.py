from eso.fan_performance import FanCurvePoint, FanPerformanceCurve
from eso.sand_air_plant import SandAirPlantSpec, simulate_sand_air_plant
from eso.sand_battery import SandBedSpec


def test_integrated_fan_bed_and_lmtd_discharge():
    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        particle_diameter_m=0.003,
        initial_temperature_c=300.0,
        maximum_solid_temperature_c=500.0,
        air_solid_heat_transfer_w_m2_k=100.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
    )
    fan = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.005, 6000.0, 0.45),
            FanCurvePoint(0.05, 4000.0, 0.60),
            FanCurvePoint(0.10, 1000.0, 0.50),
        ),
        source_reference="Synthetic curve for software test only",
        fan_model="Test fan",
    )
    spec = SandAirPlantSpec(
        bed=bed,
        fan_curve=fan,
        secondary_mass_flow_kg_s=0.5,
        exchanger_ua_w_k=1000.0,
        exchanger_minimum_approach_k=5.0,
    )
    result = simulate_sand_air_plant(
        [20.0], [25.0], [-1], spec, timestep_hours=0.1
    )
    assert result.steps[0].fan_operating_point.status == "OK"
    assert result.steps[0].bed_to_air_heat_kwh_th > 0
    assert result.total_fan_electricity_kwh_e > 0
    assert result.total_useful_heat_delivered_kwh_th >= 0
    if result.steps[0].heat_exchanger is not None:
        assert result.steps[0].heat_exchanger.minimum_approach_k >= 5.0 - 1e-7
        assert result.steps[0].useful_heat_delivered_kwh_th <= (
            result.steps[0].bed_to_air_heat_kwh_th + 1e-9
        )


def test_integrated_air_plant_can_select_epsilon_ntu_exchanger():
    bed = SandBedSpec(
        sand_mass_kg=100.0,
        bed_height_m=1.0,
        node_count=8,
        initial_temperature_c=300.0,
        maximum_solid_temperature_c=500.0,
        air_solid_heat_transfer_w_m2_k=100.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
    )
    fan = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.005, 6000.0, 0.45),
            FanCurvePoint(0.05, 4000.0, 0.60),
            FanCurvePoint(0.10, 1000.0, 0.50),
        ),
        source_reference="Synthetic curve for software test only",
        fan_model="Test fan",
    )
    spec = SandAirPlantSpec(
        bed=bed,
        fan_curve=fan,
        exchanger_method="ntu",
        secondary_mass_flow_kg_s=0.5,
        exchanger_ua_w_k=1000.0,
        exchanger_minimum_approach_k=5.0,
    )
    result = simulate_sand_air_plant(
        [20.0], [25.0], [-1], spec, timestep_hours=0.1
    )
    assert result.steps[0].fan_operating_point.status == "OK"
    assert result.steps[0].heat_exchanger is not None
    assert result.steps[0].heat_exchanger.heat_transfer_w >= 0
    assert result.steps[0].heat_exchanger.minimum_approach_k >= 5.0 - 1e-7
