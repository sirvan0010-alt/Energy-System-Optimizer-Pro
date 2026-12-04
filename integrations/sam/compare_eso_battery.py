"""Diagnostic comparison of SAM Battery SOC against ESO's AC-side dispatch.

This is intentionally a first-order comparison, not independent validation:
ESO's constant charge/discharge efficiencies are mapped symmetrically from
the SAM run's average round-trip efficiency. Results characterize the
simplified ESO model against this SAM case; they do not prove SAM accuracy.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import PySAM.Battery as Battery

from eso.storage import BatterySpec, simulate_battery
from battery_smoke import build_daily_profile


def main() -> None:
    steps = 8760
    generation_day, dispatch_day = build_daily_profile()
    generation = generation_day * 365
    dispatch = dispatch_day * 365
    # Ensure PV minus load equals the negative of SAM's dispatch command:
    # negative SAM dispatch = charge, positive = discharge.
    load = [pv + command for pv, command in zip(generation, dispatch)]
    if any(value < 0 for value in load):
        raise RuntimeError("Fixture produced a negative electric load")

    model = Battery.default("CustomGenerationBatteryResidential")
    model.BatteryCell.batt_room_temperature_celsius = [20.0] * steps
    model.SystemOutput.gen = generation
    model.Load.load = load
    model.Lifetime.system_use_lifetime_output = 1
    model.Lifetime.analysis_period = 1
    model.BatteryDispatch.batt_dispatch_choice = 2
    model.BatteryDispatch.batt_custom_dispatch = dispatch
    model.execute(0)

    sam_output = model.Outputs.export()
    battery_system = model.BatterySystem.export()
    battery_cell = model.BatteryCell.export()

    capacity_kwh = float(battery_system["batt_computed_bank_capacity"])
    max_charge_kw = float(battery_system["batt_power_charge_max_kwac"])
    max_discharge_kw = float(battery_system["batt_power_discharge_max_kwac"])
    connection_mode = float(battery_system["batt_ac_or_dc"])
    initial_soc = float(battery_cell["batt_initial_SOC"]) / 100.0
    min_soc = float(battery_cell["batt_minimum_SOC"]) / 100.0
    max_soc = float(battery_cell["batt_maximum_SOC"]) / 100.0
    rte_percent = float(sam_output["average_battery_roundtrip_efficiency"])

    if connection_mode != 1.0:
        raise RuntimeError("This diagnostic requires an AC-connected SAM battery")
    if not 0 < rte_percent <= 100:
        raise RuntimeError(f"Unexpected SAM round-trip efficiency: {rte_percent}")

    # First-order mapping only: symmetric one-way efficiency inferred from
    # the SAM run's average round-trip efficiency.
    effective_one_way_efficiency = math.sqrt(rte_percent / 100.0)
    spec = BatterySpec(
        capacity_kwh=capacity_kwh,
        max_charge_kw=max_charge_kw,
        max_discharge_kw=max_discharge_kw,
        charge_efficiency=effective_one_way_efficiency,
        discharge_efficiency=effective_one_way_efficiency,
        min_soc=min_soc,
        max_soc=max_soc,
        initial_soc=initial_soc,
        chemistry="Li-ion (SAM default code 1)",
    )
    eso_result = simulate_battery(
        generation,
        load,
        spec,
        timestep_hours=1.0,
    )

    sam_soc = [float(value) for value in sam_output["batt_SOC"]]
    eso_soc = [float(row.soc) * 100.0 for row in eso_result.hours]
    sam_battery_power_ac = [
        float(value) for value in sam_output.get("batt_power", ())
    ]
    sam_conversion_efficiency = sam_output.get(
        "average_battery_conversion_efficiency"
    )
    if len(sam_soc) != steps or len(eso_soc) != steps:
        raise RuntimeError("SAM and ESO must both return 8,760 SOC samples")
    if not all(math.isfinite(value) for value in sam_soc + eso_soc):
        raise RuntimeError("Non-finite SOC value in SAM or ESO output")

    errors = [eso - sam for eso, sam in zip(eso_soc, sam_soc)]
    abs_errors = [abs(value) for value in errors]
    mae = mean(abs_errors)
    rmse = math.sqrt(mean(value * value for value in errors))
    max_abs_error = max(abs_errors)

    result = {
        "benchmark": "SAM_vs_ESO_residential_battery_SOC",
        "classification": "DIAGNOSTIC_ONLY_NOT_INDEPENDENT_VALIDATION",
        "engine": "NLR PySAM 8.0.0 / SSC Battery",
        "configuration": "CustomGenerationBatteryResidential",
        "steps": steps,
        "timestep_hours": 1,
        "boundary": "AC-connected; PV and load series are identical at ESO boundary",
        "sam_dispatch_sign": "negative=charge, positive=discharge",
        "efficiency_mapping": "sqrt(SAM average round-trip efficiency), symmetric one-way approximation",
        "parameters": {
            "capacity_kwh": capacity_kwh,
            "max_charge_kw_ac": max_charge_kw,
            "max_discharge_kw_ac": max_discharge_kw,
            "initial_soc_percent": initial_soc * 100.0,
            "minimum_soc_percent": min_soc * 100.0,
            "maximum_soc_percent": max_soc * 100.0,
            "sam_average_round_trip_efficiency_percent": rte_percent,
            "eso_charge_efficiency": effective_one_way_efficiency,
            "eso_discharge_efficiency": effective_one_way_efficiency,
        },
        "soc_error_percentage_points": {
            "mae": mae,
            "rmse": rmse,
            "max_absolute": max_abs_error,
            "mean_signed_eso_minus_sam": mean(errors),
        },
        "sam_soc_range_percent": [min(sam_soc), max(sam_soc)],
        "sam_battery_flow_diagnostics": {
            "average_battery_conversion_efficiency_percent": (
                float(sam_conversion_efficiency)
                if sam_conversion_efficiency is not None
                else None
            ),
            "batt_power_ac_min_kw": (
                min(sam_battery_power_ac) if sam_battery_power_ac else None
            ),
            "batt_power_ac_max_kw": (
                max(sam_battery_power_ac) if sam_battery_power_ac else None
            ),
            "mean_batt_power_ac_during_charge_command_kw": (
                mean(
                    power for power, command in zip(sam_battery_power_ac, dispatch)
                    if command < 0
                )
                if sam_battery_power_ac else None
            ),
            "mean_batt_power_ac_during_discharge_command_kw": (
                mean(
                    power for power, command in zip(sam_battery_power_ac, dispatch)
                    if command > 0
                )
                if sam_battery_power_ac else None
            ),
            "annual_charge_energy_kwh": sam_output.get("batt_annual_charge_energy"),
            "annual_discharge_energy_kwh": sam_output.get("batt_annual_discharge_energy"),
            "annual_energy_loss_kwh": sam_output.get("batt_annual_energy_loss"),
            "annual_system_energy_loss_kwh": sam_output.get("batt_annual_energy_system_loss"),
        },
        "eso_soc_range_percent": [min(eso_soc), max(eso_soc)],
        "energy_profile_kwh": {
            "pv_generation": sum(generation),
            "electric_load": sum(load),
            "commanded_charge": sum(max(0.0, -value) for value in dispatch),
            "commanded_discharge": sum(max(0.0, value) for value in dispatch),
            "eso_actual_charge": sum(row.charge_kwh for row in eso_result.hours),
            "eso_actual_discharge": sum(row.discharge_kwh for row in eso_result.hours),
        },
        "interpretation": (
            "SOC trajectory comparison only. The ESO efficiency was derived "
            "from the SAM run's average RTE, so this is a calibrated diagnostic, "
            "not an independent prediction or engine-accuracy acceptance test."
        ),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
