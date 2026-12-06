"""Safety-gated boundary between ESO optimization and building automation.

This module does not communicate with hardware. It validates an optimizer
setpoint against fresh telemetry and local safety conditions, then returns a
vendor-neutral decision for a separately implemented PLC/automation adapter.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from math import isfinite


def _aware(value: datetime, name: str) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")


@dataclass(frozen=True)
class AutomationDeviceSpec:
    """Hard operating envelope for one controllable device."""

    device_id: str
    unit: str
    minimum_value: float
    maximum_value: float
    failsafe_value: float
    maximum_temperature_c: float | None = None
    minimum_temperature_c: float | None = None
    maximum_ramp_per_minute: float | None = None

    def validate(self) -> None:
        if not self.device_id.strip():
            raise ValueError("device_id must not be empty")
        if not self.unit.strip():
            raise ValueError("unit must not be empty")
        values = (self.minimum_value, self.maximum_value, self.failsafe_value)
        if not all(isfinite(value) for value in values):
            raise ValueError("device value limits must be finite")
        if self.minimum_value > self.maximum_value:
            raise ValueError("minimum_value must not exceed maximum_value")
        if not self.minimum_value <= self.failsafe_value <= self.maximum_value:
            raise ValueError("failsafe_value must be inside the device operating range")
        if self.minimum_temperature_c is not None and not isfinite(self.minimum_temperature_c):
            raise ValueError("minimum_temperature_c must be finite")
        if self.maximum_temperature_c is not None and not isfinite(self.maximum_temperature_c):
            raise ValueError("maximum_temperature_c must be finite")
        if (
            self.minimum_temperature_c is not None
            and self.maximum_temperature_c is not None
            and self.minimum_temperature_c > self.maximum_temperature_c
        ):
            raise ValueError("minimum_temperature_c must not exceed maximum_temperature_c")
        if self.maximum_ramp_per_minute is not None and (
            not isfinite(self.maximum_ramp_per_minute) or self.maximum_ramp_per_minute <= 0
        ):
            raise ValueError("maximum_ramp_per_minute must be finite and > 0")


@dataclass(frozen=True)
class AutomationTelemetry:
    """Latest measured device state and independent interlock status."""

    observed_at: datetime
    interlock_ok: bool
    manual_override: bool
    enabled: bool
    measured_value: float
    device_temperature_c: float | None = None
    last_command_value: float | None = None
    minutes_since_last_command: float | None = None


@dataclass(frozen=True)
class OptimizationSetpoint:
    """Optimizer request with an explicit validity window."""

    generated_at: datetime
    valid_until: datetime
    target_value: float


@dataclass(frozen=True)
class AutomationDecision:
    """Vendor-neutral decision; adapters must write only APPLY/FAILSAFE values."""

    device_id: str
    action: str
    command_value: float | None
    reason: str
    unit: str


def evaluate_setpoint(
    spec: AutomationDeviceSpec,
    telemetry: AutomationTelemetry,
    setpoint: OptimizationSetpoint,
    *,
    now: datetime,
    maximum_telemetry_age_seconds: float = 30.0,
) -> AutomationDecision:
    """Validate a setpoint and fail closed on stale, unsafe or invalid state.

    MANUAL_HOLD deliberately returns no value so an adapter cannot overwrite a
    local/manual command. FAILSAFE returns the configured safe value; the PLC's
    own hardwired protections remain authoritative.
    """
    spec.validate()
    _aware(now, "now")
    _aware(telemetry.observed_at, "telemetry.observed_at")
    _aware(setpoint.generated_at, "setpoint.generated_at")
    _aware(setpoint.valid_until, "setpoint.valid_until")
    if not isfinite(maximum_telemetry_age_seconds) or maximum_telemetry_age_seconds < 0:
        raise ValueError("maximum_telemetry_age_seconds must be finite and >= 0")
    if not isfinite(telemetry.measured_value):
        raise ValueError("telemetry.measured_value must be finite")
    if not isinstance(telemetry.interlock_ok, bool):
        raise TypeError("telemetry.interlock_ok must be bool")
    if not isinstance(telemetry.manual_override, bool):
        raise TypeError("telemetry.manual_override must be bool")
    if not isinstance(telemetry.enabled, bool):
        raise TypeError("telemetry.enabled must be bool")

    def failsafe(reason: str) -> AutomationDecision:
        return AutomationDecision(
            spec.device_id, "FAILSAFE", spec.failsafe_value, reason, spec.unit
        )

    if telemetry.manual_override:
        return AutomationDecision(
            spec.device_id, "MANUAL_HOLD", None,
            "Manual override is active; automation must not write a setpoint.", spec.unit,
        )
    if telemetry.observed_at > now:
        return failsafe("Telemetry timestamp is in the future.")
    age = (now - telemetry.observed_at).total_seconds()
    if age > maximum_telemetry_age_seconds:
        return failsafe("Telemetry is stale.")
    if not telemetry.enabled:
        return failsafe("Device is disabled.")
    if not telemetry.interlock_ok:
        return failsafe("Independent safety interlock is not healthy.")

    temperature_limits_configured = (
        spec.minimum_temperature_c is not None or spec.maximum_temperature_c is not None
    )
    if temperature_limits_configured and telemetry.device_temperature_c is None:
        return failsafe("Required device temperature telemetry is missing.")
    if telemetry.device_temperature_c is not None:
        temperature = telemetry.device_temperature_c
        if not isfinite(temperature):
            return failsafe("Device temperature telemetry is not finite.")
        if spec.minimum_temperature_c is not None and temperature < spec.minimum_temperature_c:
            return failsafe("Device temperature is below its permitted range.")
        if spec.maximum_temperature_c is not None and temperature >= spec.maximum_temperature_c:
            return failsafe("Device temperature reached its upper safety limit.")

    if setpoint.generated_at > now or setpoint.valid_until < now:
        return failsafe("Optimizer setpoint is not currently valid.")
    if setpoint.valid_until < setpoint.generated_at:
        return failsafe("Optimizer setpoint validity window is inverted.")
    if not isfinite(setpoint.target_value):
        return failsafe("Optimizer target is not finite.")

    target = min(spec.maximum_value, max(spec.minimum_value, setpoint.target_value))
    reason = "Optimizer setpoint accepted."
    action = "APPLY"
    if target != setpoint.target_value:
        reason = "Optimizer setpoint was clamped to the device operating range."
        action = "LIMITED"

    if spec.maximum_ramp_per_minute is not None and telemetry.last_command_value is not None:
        elapsed = telemetry.minutes_since_last_command
        if elapsed is None or not isfinite(elapsed) or elapsed <= 0:
            return failsafe("Ramp limiting requires a positive elapsed time since the last command.")
        ramp = spec.maximum_ramp_per_minute * elapsed
        ramp_limited = min(
            telemetry.last_command_value + ramp,
            max(telemetry.last_command_value - ramp, target),
        )
        if ramp_limited != target:
            target = ramp_limited
            action = "LIMITED"
            reason = "Optimizer setpoint was limited by the configured ramp rate."

    return AutomationDecision(spec.device_id, action, target, reason, spec.unit)
