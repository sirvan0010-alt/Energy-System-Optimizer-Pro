"""Smoke test for the optional NLR PySAM battery engine.

This is an execution/packaging proof-of-concept, not yet a numerical validation
against ESO. The profile follows the upstream PySAM custom-dispatch example.
All powers are kW and the simulation timestep is one hour.
"""
from __future__ import annotations

import json
import math
from importlib.metadata import version

import PySAM.Battery as Battery


def build_daily_profile() -> tuple[list[float], list[float]]:
    # Deterministic 24-hour generation and manual battery power profile.
    # Negative dispatch means charge; positive means discharge (SAM convention).
    generation = [
        0, 0, 0, 0, 0, 0, 0, 200, 400, 600, 800, 1000,
        1000, 1000, 1000, 800, 600, 400, 200, 0, 0, 0, 0, 0,
    ]
    dispatch = [
        0, 0, 0, 0, 0, 0, 0, -200, -400, -600, -800, -1000,
        -1000, 0, 0, 200, 400, 600, 800, 1000, 1000, 0, 0, 0,
    ]
    return generation, dispatch


def main() -> None:
    steps = 8760
    generation_day, dispatch_day = build_daily_profile()
    generation = generation_day * 365
    dispatch = dispatch_day * 365

    model = Battery.default("CustomGenerationBatterySingleOwner")
    model.BatteryCell.batt_room_temperature_celsius = [20.0] * steps
    model.SystemOutput.gen = generation
    model.Lifetime.system_use_lifetime_output = 1
    model.Lifetime.analysis_period = 1
    model.BatteryDispatch.batt_dispatch_choice = 3
    model.BatteryDispatch.batt_custom_dispatch = dispatch

    model.execute(0)
    output = model.Outputs.export()

    soc = tuple(float(value) for value in output["batt_SOC"])
    round_trip_efficiency = float(output["average_battery_roundtrip_efficiency"])
    cycles = tuple(float(value) for value in output["batt_cycles"])

    if len(soc) != steps:
        raise RuntimeError(f"Expected {steps} SOC values, received {len(soc)}")
    if not all(math.isfinite(value) for value in soc):
        raise RuntimeError("SAM returned a non-finite battery SOC value")
    if not math.isfinite(round_trip_efficiency):
        raise RuntimeError("SAM returned a non-finite round-trip efficiency")

    result = {
        "engine": "NLR PySAM / SSC Battery",
        "pysam_version": version("NLR-PySAM"),
        "configuration": "CustomGenerationBatterySingleOwner",
        "timestep_hours": 1,
        "steps": steps,
        "soc_samples": len(soc),
        "soc_min_fraction": min(soc),
        "soc_max_fraction": max(soc),
        "round_trip_efficiency_fraction": round_trip_efficiency,
        "maximum_reported_cycles": max(cycles) if cycles else None,
        "status": "SMOKE_TEST_PASSED",
        "validation_status": "NOT_YET_BENCHMARKED_AGAINST_ESO",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
