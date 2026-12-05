import math

import pytest

from eso.sand_sizing import SandBatteryDesignRequest, design_sand_battery


def test_sizing_hits_requested_usable_capacity_with_explicit_utilization():
    request = SandBatteryDesignRequest(
        usable_capacity_kwh_th=100,
        usable_temperature_swing_k=300,
        bed_height_m=2,
        discharge_power_kw_th=10,
        utilization_factor=0.80,
    )
    result = design_sand_battery(request)
    assert result.user_derated_capacity_kwh_th == pytest.approx(100)
    assert result.estimated_usable_capacity_kwh_th == pytest.approx(100)  # legacy alias
    assert result.ideal_capacity_kwh_th == pytest.approx(125)
    assert result.sand_mass_kg > 0
    assert result.packed_volume_m3 == pytest.approx(
        result.sand_mass_kg / (2650 * (1 - 0.40))
    )
    assert result.vessel_internal_diameter_m == pytest.approx(
        math.sqrt(4 * result.cross_section_area_m2 / math.pi)
    )


def test_air_flow_is_derived_from_thermal_power_and_temperature_drop():
    request = SandBatteryDesignRequest(
        usable_capacity_kwh_th=50,
        usable_temperature_swing_k=250,
        bed_height_m=1.5,
        discharge_power_kw_th=8,
        air_temperature_drop_k=100,
    )
    result = design_sand_battery(request)
    expected = 8000 / (1005 * 100)
    assert result.required_air_mass_flow_kg_s == pytest.approx(expected)
    assert result.required_air_volume_flow_m3_h == pytest.approx(
        expected / 1.2 * 3600
    )
    assert result.estimated_bed_pressure_drop_pa > 0
    assert result.estimated_ideal_fan_electric_power_kw > 0


def test_heater_input_uses_explicit_efficiency():
    result = design_sand_battery(SandBatteryDesignRequest(
        usable_capacity_kwh_th=20,
        usable_temperature_swing_k=200,
        bed_height_m=1,
        discharge_power_kw_th=5,
        heater_efficiency=0.90,
    ))
    assert result.estimated_heater_electrical_input_kw == pytest.approx(5 / 0.90)


def test_pressure_drop_limit_is_reported_not_silently_ignored():
    result = design_sand_battery(SandBatteryDesignRequest(
        usable_capacity_kwh_th=20,
        usable_temperature_swing_k=200,
        bed_height_m=1,
        discharge_power_kw_th=20,
        maximum_pressure_drop_pa=1,
    ))
    assert any("exceeds" in warning for warning in result.warnings)
    assert result.status == "PRESSURE_DROP_EXCESSIVE"
    assert result.bed_only_fan_electric_power_kw == pytest.approx(
        result.estimated_ideal_fan_electric_power_kw
    )
    assert result.user_supplied_utilization_factor == pytest.approx(0.85)
    assert "NOT_TRANSIENTLY_DELIVERABLE" in result.capacity_basis


@pytest.mark.parametrize(
    "kwargs",
    [
        {"usable_capacity_kwh_th": 0},
        {"usable_temperature_swing_k": 0},
        {"bed_height_m": -1},
        {"discharge_power_kw_th": float("nan")},
        {"void_fraction": 1.0},
        {"particle_sphericity": 1.1},
        {"utilization_factor": 0},
        {"fan_efficiency": 1.1},
        {"node_count": 0},
    ],
)
def test_invalid_design_inputs_are_rejected(kwargs):
    values = {
        "usable_capacity_kwh_th": 30,
        "usable_temperature_swing_k": 250,
        "bed_height_m": 1.5,
        "discharge_power_kw_th": 5,
    }
    values.update(kwargs)
    with pytest.raises(ValueError):
        design_sand_battery(SandBatteryDesignRequest(**values))



def test_sizing_requires_explicit_override_for_quartz_transition_range():
    request = SandBatteryDesignRequest(
        usable_capacity_kwh_th=20,
        usable_temperature_swing_k=550,
        bed_height_m=1,
        discharge_power_kw_th=2,
    )
    with pytest.raises(ValueError, match="alpha-beta transition risk zone"):
        design_sand_battery(request)



def test_sizing_separates_charge_and_discharge_power_and_airflow():
    request = SandBatteryDesignRequest(
        usable_capacity_kwh_th=100,
        usable_temperature_swing_k=300,
        bed_height_m=2,
        discharge_power_kw_th=8,
        charge_power_kw_th=4,
        air_temperature_drop_k=100,
        charge_air_temperature_drop_k=200,
        heater_efficiency=0.90,
    )
    result = design_sand_battery(request)
    assert result.target_charge_power_kw_th == pytest.approx(4)
    assert result.target_discharge_power_kw_th == pytest.approx(8)
    assert result.required_air_mass_flow_kg_s == pytest.approx(8000 / (1005 * 100))
    assert result.required_charge_air_mass_flow_kg_s == pytest.approx(4000 / (1005 * 200))
    assert result.estimated_heater_electrical_input_kw == pytest.approx(4 / 0.90)
    assert not result.charge_power_assumed_equal_to_discharge


def test_sizing_discloses_when_charge_power_is_assumed_equal_to_discharge():
    result = design_sand_battery(SandBatteryDesignRequest(
        usable_capacity_kwh_th=20,
        usable_temperature_swing_k=200,
        bed_height_m=1,
        discharge_power_kw_th=5,
    ))
    assert result.charge_power_assumed_equal_to_discharge
    assert any("assumed equal" in warning for warning in result.warnings)


def test_sizing_status_rejects_charge_pressure_excess_when_discharge_is_below_limit():
    result = design_sand_battery(SandBatteryDesignRequest(
        usable_capacity_kwh_th=50.0,
        usable_temperature_swing_k=300.0,
        bed_height_m=2.0,
        discharge_power_kw_th=5.0,
        charge_power_kw_th=15.0,
        air_temperature_drop_k=150.0,
        charge_air_temperature_drop_k=80.0,
        maximum_pressure_drop_pa=5000.0,
        material_key="coarse_silica_0_8_2",
        void_fraction=0.40,
        particle_sphericity=1.0,
    ))
    assert result.estimated_bed_pressure_drop_pa <= 5000.0
    assert result.estimated_charge_bed_pressure_drop_pa > 5000.0
    assert result.status == "PRESSURE_DROP_EXCESSIVE"
