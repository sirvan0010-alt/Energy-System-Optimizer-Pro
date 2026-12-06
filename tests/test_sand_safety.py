from eso.sand_safety import (
    SandSafetyLimits,
    SandSafetyOperatingState,
    evaluate_sand_safety,
)


def limits():
    return SandSafetyLimits(
        maximum_bed_temperature_c=500.0,
        maximum_sheath_temperature_c=650.0,
        maximum_vessel_pressure_pa=150_000.0,
        maximum_temperature_gradient_k_m=100.0,
        maximum_moisture_mass_fraction=0.001,
    )


def state(**overrides):
    values = {
        "bed_temperatures_c": (300.0, 320.0, 340.0),
        "sheath_temperature_c": 500.0,
        "vessel_pressure_pa": 101_325.0,
        "air_mass_flow_kg_s": 0.05,
        "heater_electrical_power_kw": 5.0,
        "fan_running": True,
        "moisture_mass_fraction": 0.0,
        "sensor_validity": (True, True, True),
    }
    values.update(overrides)
    return SandSafetyOperatingState(**values)


def test_normal_state_passes_configured_safety_checks():
    result = evaluate_sand_safety(limits(), state(), node_spacing_m=0.5)
    assert result.status == "OK"
    assert result.safe_to_operate is True
    assert result.trip_reasons == ()


def test_heater_without_flow_and_overtemperature_trigger_trip():
    result = evaluate_sand_safety(
        limits(),
        state(
            bed_temperatures_c=(300.0, 510.0, 520.0),
            air_mass_flow_kg_s=0.0,
            fan_running=False,
        ),
        node_spacing_m=0.5,
    )
    assert result.status == "TRIP"
    assert "BED_TEMPERATURE_LIMIT_EXCEEDED" in result.trip_reasons
    assert "HEATER_ENERGIZED_WITHOUT_CONFIRMED_AIRFLOW" in result.trip_reasons


def test_unknown_moisture_at_high_temperature_is_warning_not_false_safe_claim():
    result = evaluate_sand_safety(
        limits(), state(moisture_mass_fraction=None), node_spacing_m=0.5
    )
    assert result.status == "WARNING"
    assert result.safe_to_operate is False
    assert "MOISTURE_NOT_CHARACTERIZED_AT_HIGH_TEMPERATURE" in result.warnings


def test_pressure_gradient_sensor_and_moisture_limits_trigger_trip():
    result = evaluate_sand_safety(
        limits(),
        state(
            bed_temperatures_c=(300.0, 400.0, 520.0),
            vessel_pressure_pa=160_000.0,
            moisture_mass_fraction=0.01,
            sensor_validity=(True, False, True),
        ),
        node_spacing_m=0.5,
    )
    assert result.status == "TRIP"
    assert "VESSEL_PRESSURE_LIMIT_EXCEEDED" in result.trip_reasons
    assert "TEMPERATURE_GRADIENT_LIMIT_EXCEEDED" in result.trip_reasons
    assert "MOISTURE_LIMIT_EXCEEDED" in result.trip_reasons
    assert "SENSOR_VALIDITY_FAILURE" in result.trip_reasons


def test_missing_node_spacing_is_reported_as_warning():
    result = evaluate_sand_safety(limits(), state())
    assert "TEMPERATURE_GRADIENT_NOT_EVALUATED_NO_NODE_SPACING" in result.warnings
