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
    # Deterministic 24-hour generation and battery power dispatch profile.
    # Negative dispatch means charge; positive means discharge (SAM convention).
    generation = [
        0, 0, 0, 0, 0, 0, 0, 0.2, 0.4, 0.6, 0.8, 1.0,
        1.0, 1.0, 1.0, 0.8, 0.6, 0.4, 0.2, 0, 0, 0, 0, 0,
    ]
    dispatch = [
        0, 0, 0, 0, 0, 0, 0, -0.2, -0.4, -0.6, -0.8, -1.0,
        -1.0, 0, 0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.0, 0, 0, 0,
    ]
    return generation, dispatch


def main() -> None:
    steps = 8760
    generation_day, dispatch_day = build_daily_profile()
    generation = generation_day * 365
    dispatch = dispatch_day * 365

    model = Battery.default("CustomGenerationBatteryResidential")
    model.BatteryCell.batt_room_temperature_celsius = [20.0] * steps
    model.SystemOutput.gen = generation
    model.Lifetime.system_use_lifetime_output = 1
    model.Lifetime.analysis_period = 1
    model.BatteryDispatch.batt_dispatch_choice = 2
    model.BatteryDispatch.batt_custom_dispatch = dispatch

    model.execute(0)
    output = model.Outputs.export()

    soc = tuple(float(value) for value in output["batt_SOC"])
    round_trip_efficiency_percent = float(output["average_battery_roundtrip_efficiency"])
    cycles = tuple(float(value) for value in output["batt_cycles"])

    if len(soc) != steps:
        raise RuntimeError(f"Expected {steps} SOC values, received {len(soc)}")
    if not all(math.isfinite(value) for value in soc):
        raise RuntimeError("SAM returned a non-finite battery SOC value")
    if min(soc) >= 50.0 or max(soc) <= 50.0:
        raise RuntimeError("Custom dispatch did not produce both charging and discharging SOC movement")
    if not math.isfinite(round_trip_efficiency_percent):
        raise RuntimeError("SAM returned a non-finite round-trip efficiency")

    battery_system = model.BatterySystem.export()
    battery_cell = model.BatteryCell.export()
    selected_parameters = {
        "nominal_bank_capacity_kwh": battery_system.get("batt_computed_bank_capacity"),
        "max_charge_power_kw_ac": battery_system.get("batt_power_charge_max_kwac"),
        "max_discharge_power_kw_ac": battery_system.get("batt_power_discharge_max_kwac"),
        "battery_ac_or_dc_mode": battery_system.get("batt_ac_or_dc"),
        "ac_to_dc_efficiency_percent": battery_system.get("batt_ac_dc_efficiency"),
        "dc_to_ac_efficiency_percent": battery_system.get("batt_dc_ac_efficiency"),
        "initial_soc_percent": battery_cell.get("batt_initial_SOC"),
        "minimum_soc_percent": battery_cell.get("batt_minimum_SOC"),
        "maximum_soc_percent": battery_cell.get("batt_maximum_SOC"),
        "chemistry_code": battery_cell.get("batt_chem"),
    }

    capacity_kwh = selected_parameters["nominal_bank_capacity_kwh"]
    charge_kw = selected_parameters["max_charge_power_kw_ac"]
    discharge_kw = selected_parameters["max_discharge_power_kw_ac"]
    if capacity_kwh is None or capacity_kwh > 100.0:
        raise RuntimeError(
            f"Residential configuration has unexpected capacity: {capacity_kwh} kWh"
        )
    if (
        charge_kw is None
        or discharge_kw is None
        or charge_kw > 50.0
        or discharge_kw > 50.0
    ):
        raise RuntimeError("Residential configuration has unexpected battery power limits")

    result = {
        "engine": "NLR PySAM / SSC Battery",
        "pysam_version": version("NLR-PySAM"),
        "configuration": "CustomGenerationBatteryResidential",
        "timestep_hours": 1,
        "steps": steps,
        "sam_battery_parameters": selected_parameters,
        "soc_samples": len(soc),
        "soc_min_percent": min(soc),
        "soc_max_percent": max(soc),
        "round_trip_efficiency_percent": round_trip_efficiency_percent,
        "maximum_reported_cycles": max(cycles) if cycles else None,
        "status": "SMOKE_TEST_PASSED",
        "validation_status": "NOT_YET_BENCHMARKED_AGAINST_ESO",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
