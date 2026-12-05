"""Shared, unit-explicit numerical contracts for simulation models."""

from __future__ import annotations

from math import isfinite

MODEL_CONTRACT_SCHEMA_VERSION = "1.0.0"


def energy_balance_residual_kwh(
    input_energy_kwh: float,
    output_energy_kwh: float,
    storage_change_kwh: float,
    losses_kwh: float,
) -> float:
    """Return input - output - storage change - losses, in kWh.

    storage_change_kwh is final stored energy minus initial stored energy;
    it may therefore be negative. All other terms must be finite and >= 0.
    """
    for name, value in (
        ("input_energy_kwh", input_energy_kwh),
        ("output_energy_kwh", output_energy_kwh),
        ("losses_kwh", losses_kwh),
    ):
        if not isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and >= 0")
    if not isfinite(storage_change_kwh):
        raise ValueError("storage_change_kwh must be finite")
    return input_energy_kwh - output_energy_kwh - storage_change_kwh - losses_kwh
