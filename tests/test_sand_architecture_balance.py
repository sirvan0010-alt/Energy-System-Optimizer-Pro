from eso.fan_performance import FanCurvePoint, FanPerformanceCurve
from eso.sand_air_plant import SandAirPlantSpec, simulate_sand_air_plant
from eso.sand_architecture_balance import (
    balance_electric_hot_air_heater,
    balance_embedded_tube,
    balance_protected_direct_heater,
    balance_sand_air_plant_discharge,
)
from eso.sand_battery import SandBedSpec
from eso.sand_heating import (
    ElectricAirHeaterSpec,
    EmbeddedTubeSpec,
    ProtectedDirectHeaterSpec,
    simulate_electric_air_heated_sand_bed,
    simulate_embedded_tube_sand_bed,
    simulate_protected_direct_heater_sand_bed,
)


def bed(**kwargs):
    values = {
        "sand_mass_kg": 100.0,
        "bed_height_m": 1.0,
        "node_count": 8,
        "particle_diameter_m": 0.003,
        "initial_temperature_c": 20.0,
        "maximum_solid_temperature_c": 500.0,
        "air_solid_heat_transfer_w_m2_k": 100.0,
        "wall_u_value_w_m2_k": 0.1,
        "maximum_pressure_drop_pa": None,
    }
    values.update(kwargs)
    return SandBedSpec(**values)


def test_independent_direct_electric_balance_closes():
    spec = bed()
    heater = ProtectedDirectHeaterSpec(
        rated_electrical_power_kw=5.0,
        number_of_elements=4,
        heat_transfer_area_per_element_m2=0.05,
        overall_heat_transfer_w_m2_k=500.0,
        maximum_sheath_temperature_c=500.0,
        efficiency=0.98,
    )
    result = simulate_protected_direct_heater_sand_bed(
        [1.0, 1.0], spec, heater, timestep_hours=0.1
    )
    balance = balance_protected_direct_heater(result, spec)
    balance.assert_closed(1e-8)


def test_independent_electric_hot_air_balance_closes():
    spec = bed()
    heater = ElectricAirHeaterSpec(
        rated_electrical_power_kw=5.0,
        efficiency=0.98,
        maximum_outlet_air_temperature_c=500.0,
    )
    result = simulate_electric_air_heated_sand_bed(
        [100.0], [0.1], [2.0], spec, heater, timestep_hours=0.1
    )
    balance = balance_electric_hot_air_heater(
        result, spec, timestep_hours=0.1
    )
    balance.assert_closed(1e-7)


def test_independent_embedded_tube_boundary_balance_closes():
    spec = bed()
    tube = EmbeddedTubeSpec(
        tube_outer_diameter_m=0.025,
        tube_inner_diameter_m=0.020,
        total_tube_length_m=20.0,
        overall_heat_transfer_w_m2_k=100.0,
        fluid_density_kg_m3=1000.0,
        fluid_specific_heat_j_kg_k=4180.0,
        fluid_dynamic_viscosity_pa_s=0.001,
    )
    result = simulate_embedded_tube_sand_bed(
        [200.0], [0.1], spec, tube, timestep_hours=0.1
    )
    balance = balance_embedded_tube(result, spec)
    balance.assert_closed(1e-7)


def test_independent_air_plant_discharge_balance_closes():
    spec = bed(initial_temperature_c=300.0)
    fan = FanPerformanceCurve(
        points=(
            FanCurvePoint(0.005, 6000.0, 0.45),
            FanCurvePoint(0.05, 4000.0, 0.60),
            FanCurvePoint(0.10, 1000.0, 0.50),
        ),
        source_reference="Synthetic curve for software test only",
        fan_model="Test fan",
    )
    plant = SandAirPlantSpec(
        bed=spec,
        fan_curve=fan,
        secondary_mass_flow_kg_s=0.5,
        exchanger_ua_w_k=1000.0,
        exchanger_minimum_approach_k=5.0,
    )
    result = simulate_sand_air_plant(
        [20.0], [25.0], [-1], plant, timestep_hours=0.1
    )
    balance = balance_sand_air_plant_discharge(result, spec)
    balance.assert_closed(1e-7)
