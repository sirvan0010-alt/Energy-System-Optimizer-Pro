"""Explicit DC-link allocation between a resistance-heater branch and inverter.

Inputs are measured/modelled power at one common DC link. This module does
not infer PV string MPP, MPPT tracking or converter behaviour from nameplate
power; those remain explicit upstream inputs.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

import numpy as np


@dataclass(frozen=True)
class PVDCBranchSpec:
    """Electrical limits and conversion efficiencies for one DC diversion path."""

    heater_converter_efficiency: float
    heater_max_input_power_kw: float
    heater_max_input_current_a: float
    heater_min_input_voltage_v: float
    heater_max_input_voltage_v: float
    inverter_efficiency: float
    inverter_max_dc_input_power_kw: float
    source_reference: str

    def validate(self) -> None:
        if not self.source_reference.strip():
            raise ValueError("source_reference is required")
        for name in (
            "heater_max_input_power_kw", "heater_max_input_current_a",
            "heater_min_input_voltage_v", "heater_max_input_voltage_v",
            "inverter_max_dc_input_power_kw",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if self.heater_min_input_voltage_v >= self.heater_max_input_voltage_v:
            raise ValueError("Heater converter minimum voltage must be below maximum voltage")
        for name in ("heater_converter_efficiency", "inverter_efficiency"):
            value = getattr(self, name)
            if not isfinite(value) or not 0 < value <= 1:
                raise ValueError(f"{name} must be in (0, 1]")


@dataclass(frozen=True)
class PVDCAllocationResult:
    heater_dc_input_kw: np.ndarray
    heater_terminal_power_kw: np.ndarray
    inverter_dc_input_kw: np.ndarray
    inverter_ac_output_kw: np.ndarray
    curtailed_dc_power_kw: np.ndarray
    heater_converter_loss_kw: np.ndarray
    inverter_conversion_loss_kw: np.ndarray
    dc_balance_residual_kw: np.ndarray


def allocate_pv_dc_link_power(
    dc_link_available_kw: Sequence[float],
    dc_link_voltage_v: Sequence[float],
    heater_requested_terminal_kw: Sequence[float],
    spec: PVDCBranchSpec,
) -> PVDCAllocationResult:
    """Give the DC heater branch priority, then send remaining DC power to inverter.

    The requested heater power is measured at the heater terminals. The DC/DC
    converter input is therefore request / efficiency, capped by its power and
    voltage-current limits. Remaining DC-link power is offered to the inverter.
    Every input is hourly average power over the same interval.
    """
    spec.validate()
    arrays = [
        np.asarray(values, dtype=float)
        for values in (
            dc_link_available_kw, dc_link_voltage_v, heater_requested_terminal_kw
        )
    ]
    n = len(arrays[0])
    if n == 0 or any(a.shape != (n,) for a in arrays):
        raise ValueError("DC-link input profiles must be non-empty and have equal lengths")
    if any(not np.isfinite(a).all() for a in arrays):
        raise ValueError("DC-link input profiles must contain only finite values")
    available, voltage, requested = arrays
    if np.any(available < 0) or np.any(requested < 0) or np.any(voltage <= 0):
        raise ValueError("DC power/request must be >= 0 and voltage must be > 0")

    heater_limit = np.minimum(
        spec.heater_max_input_power_kw,
        voltage * spec.heater_max_input_current_a / 1000.0,
    )
    # A branch above its converter's maximum DC input voltage is unavailable;
    # do not silently clamp the voltage and pretend the converter can operate.
    heater_limit = np.where(
        (voltage >= spec.heater_min_input_voltage_v)
        & (voltage <= spec.heater_max_input_voltage_v),
        heater_limit,
        0.0
    )
    heater_dc = np.minimum(
        available,
        np.minimum(heater_limit, requested / spec.heater_converter_efficiency),
    )
    heater_terminal = heater_dc * spec.heater_converter_efficiency
    remaining = np.maximum(available - heater_dc, 0.0)
    inverter_dc = np.minimum(remaining, spec.inverter_max_dc_input_power_kw)
    inverter_ac = inverter_dc * spec.inverter_efficiency
    curtailed = np.maximum(remaining - inverter_dc, 0.0)
    heater_loss = heater_dc - heater_terminal
    inverter_loss = inverter_dc - inverter_ac
    residual = available - heater_dc - inverter_dc - curtailed

    if np.max(np.abs(residual)) > 1e-9:
        raise RuntimeError("DC-link allocation violates its source power balance")
    if np.any(heater_dc > heater_limit + 1e-9):
        raise RuntimeError("DC heater branch exceeds its voltage/current/power limit")
    return PVDCAllocationResult(
        heater_dc_input_kw=heater_dc,
        heater_terminal_power_kw=heater_terminal,
        inverter_dc_input_kw=inverter_dc,
        inverter_ac_output_kw=inverter_ac,
        curtailed_dc_power_kw=curtailed,
        heater_converter_loss_kw=heater_loss,
        inverter_conversion_loss_kw=inverter_loss,
        dc_balance_residual_kw=residual,
    )
