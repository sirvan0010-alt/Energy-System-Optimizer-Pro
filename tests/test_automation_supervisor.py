import pytest

from eso.automation.supervisor import (
    AutomationDeviceSpec,
    AutomationTelemetry,
    OptimizationSetpoint,
    evaluate_setpoint,
)


def _datetime(year, month, day, hour, minute):
    from datetime import UTC, datetime

    return datetime(year, month, day, hour, minute, tzinfo=UTC)


def _delta(**kwargs):
    from datetime import timedelta

    return timedelta(**kwargs)


NOW = _datetime(2026, 12, 6, 12, 0)


def spec(**overrides):
    values = {
        "device_id": "tank_heater_1",
        "unit": "kW",
        "minimum_value": 0.0,
        "maximum_value": 3.0,
        "failsafe_value": 0.0,
        "maximum_temperature_c": 80.0,
        "maximum_ramp_per_minute": 0.5,
    }
    values.update(overrides)
    return AutomationDeviceSpec(**values)


def telemetry(**overrides):
    values = {
        "observed_at": NOW - _delta(seconds=5),
        "interlock_ok": True,
        "manual_override": False,
        "enabled": True,
        "measured_value": 1.0,
        "device_temperature_c": 55.0,
        "last_command_value": 1.0,
        "minutes_since_last_command": 2.0,
    }
    values.update(overrides)
    return AutomationTelemetry(**values)


def command(**overrides):
    values = {
        "generated_at": NOW - dt.timedelta(seconds=2),
        "valid_until": NOW + dt.timedelta(seconds=20),
        "target_value": 2.0,
    }
    values.update(overrides)
    return OptimizationSetpoint(**values)


def decide(device=None, state=None, request=None, **kwargs):
    return evaluate_setpoint(
        device or spec(), state or telemetry(), request or command(), now=NOW, **kwargs
    )


def test_accepts_valid_setpoint_within_ramp_limit():
    result = decide()
    assert result.action == "APPLY"
    assert result.command_value == pytest.approx(2.0)


def test_clamps_target_to_hard_device_range():
    result = decide(
        device=spec(maximum_ramp_per_minute=None),
        request=command(target_value=9.0),
    )
    assert result.action == "LIMITED"
    assert result.command_value == 3.0


def test_stale_telemetry_fails_safe():
    result = decide(state=telemetry(observed_at=NOW - dt.timedelta(seconds=31)))
    assert result.action == "FAILSAFE"
    assert result.command_value == 0.0


def test_failed_interlock_fails_safe():
    result = decide(state=telemetry(interlock_ok=False))
    assert result.action == "FAILSAFE"
    assert "interlock" in result.reason


def test_manual_override_never_emits_a_write_value():
    result = decide(state=telemetry(manual_override=True))
    assert result.action == "MANUAL_HOLD"
    assert result.command_value is None


def test_overtemperature_fails_safe():
    result = decide(state=telemetry(device_temperature_c=80.0))
    assert result.action == "FAILSAFE"


def test_missing_required_temperature_fails_safe():
    result = decide(state=telemetry(device_temperature_c=None))
    assert result.action == "FAILSAFE"


def test_expired_optimizer_command_fails_safe():
    result = decide(request=command(valid_until=NOW - dt.timedelta(seconds=1)))
    assert result.action == "FAILSAFE"


def test_future_telemetry_fails_safe():
    result = decide(state=telemetry(observed_at=NOW + dt.timedelta(seconds=1)))
    assert result.action == "FAILSAFE"


def test_ramp_rate_limits_change_from_last_command():
    result = decide(
        state=telemetry(last_command_value=1.0, minutes_since_last_command=1.0),
        request=command(target_value=3.0),
    )
    assert result.action == "LIMITED"
    assert result.command_value == pytest.approx(1.5)


def test_ramp_rate_requires_elapsed_time_when_previous_command_is_known():
    result = decide(state=telemetry(minutes_since_last_command=None))
    assert result.action == "FAILSAFE"


def test_manual_override_is_checked_before_stale_telemetry():
    result = decide(
        state=telemetry(manual_override=True, observed_at=NOW - dt.timedelta(hours=1))
    )
    assert result.action == "MANUAL_HOLD"


def test_invalid_failsafe_outside_operating_range_is_rejected():
    with pytest.raises(ValueError, match="failsafe_value"):
        decide(device=spec(failsafe_value=4.0))


def test_naive_clock_is_rejected():
    with pytest.raises(ValueError, match="timezone-aware"):
        supervisor.evaluate_setpoint(
            spec(), telemetry(), command(), now=_datetime(2026, 12, 6, 12, 0)
        )


def test_invalid_temperature_limits_are_rejected():
    with pytest.raises(ValueError, match="minimum_temperature_c"):
        decide(device=spec(minimum_temperature_c=90.0, maximum_temperature_c=80.0))
