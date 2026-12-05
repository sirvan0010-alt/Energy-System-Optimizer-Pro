"""Windows smoke test for the optional BREOS 0.8.1 engine.

Uses a short deterministic synthetic weather/load profile. This checks API,
offline operation, PV model execution and both battery topologies; it is not
a site-yield estimate or an independent accuracy validation.
"""
from __future__ import annotations

import json
from importlib.metadata import version

import numpy as np
import pandas as pd
from pvlib.location import Location

from breos import BatteryConfig, calculate_pv_production_dc, get_module, simulate_energy_balance
from breos.weather import WEATHER_METADATA_KEY


def build_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    index = pd.date_range("2023-06-01", periods=24 * 7, freq="h", tz="Europe/Prague")
    hour = index.hour.to_numpy(dtype=float)
    daylight = np.clip(np.sin(np.pi * (hour - 6.0) / 12.0), 0.0, None)
    ghi = 750.0 * daylight
    weather = pd.DataFrame(
        {
            "ghi": ghi,
            "dni": 0.72 * ghi,
            "dhi": 0.28 * ghi,
            "temp_air": 21.0 + 7.0 * daylight,
            "wind_speed": np.full(len(index), 2.0),
        },
        index=index,
    )
    weather.attrs[WEATHER_METADATA_KEY] = {
        "radiation_time_basis": "instant",
        "timestamp_label_basis": "instant",
        "irradiance_time_offset_hours": 0.0,
    }
    load_w = 650.0 + np.where((hour >= 17.0) & (hour < 23.0), 500.0, 0.0)
    load = pd.DataFrame({"House": load_w}, index=index)
    battery_temperature = pd.Series(25.0, index=index, name="battery_temperature_c")
    return weather, load, battery_temperature


def run_case(
    *,
    coupling: str,
    pv_dc: pd.Series,
    load: pd.DataFrame,
    battery_temperature: pd.Series,
) -> dict[str, float | int | str]:
    common = {
        "nominal_energy_wh": 12_000.0,
        "min_soc": 0.10,
        "max_soc": 0.90,
        "charge_efficiency": 0.95,
        "discharge_efficiency": 0.95,
        "enable_replacement": False,
        "thermal_resistance_k_per_w": 0.05,
        "inverter_efficiency": 0.96,
        "inverter_ac_capacity_w": 4_000.0,
        "power_limit_c_rate": 0.5,
        "coupling": coupling,
    }
    if coupling == "ac":
        common.update(
            {
                "battery_inverter_ac_capacity_w": 3_000.0,
                "battery_inverter_efficiency": 0.96,
            }
        )
    battery = BatteryConfig(**common)
    frame, _total_pv_wh, _summary, replacements, _degradation = simulate_energy_balance(
        pv_dc=pv_dc,
        houseload=load,
        battery_config=battery,
        freq="h",
        temperature_series=battery_temperature,
        initial_energy_wh=6_000.0,
        execution_backend="python",
    )
    numeric = frame.select_dtypes(include=[np.number]).to_numpy(dtype=float)
    if not np.isfinite(numeric).all():
        raise RuntimeError(f"{coupling} battery run returned non-finite result values")
    if len(frame) != len(pv_dc):
        raise RuntimeError(f"{coupling} battery run returned an unexpected number of rows")

    charge_column = "PV_AC_To_Battery" if coupling == "ac" else "PV_DC_To_Battery"
    charge_wh = float(frame[charge_column].sum())
    discharge_wh = float(frame["Battery_AC_To_Load"].sum())

    # Reconcile PV energy at the correct electrical boundaries. In DC
    # coupling, PV can charge the battery before the PV inverter; in AC
    # coupling it passes through the PV inverter before the battery inverter.
    pv_dc_wh = float(frame["PV_DC"].sum())
    pv_dc_to_battery_wh = float(frame["PV_DC_To_Battery"].sum())
    pv_dc_to_inverter_wh = float(frame["PV_DC_To_Inverter"].sum())
    pv_dc_curtailed_wh = float(frame["PV_DC_Curtailed"].sum())
    pv_dc_residual_wh = pv_dc_wh - pv_dc_to_battery_wh - pv_dc_to_inverter_wh - pv_dc_curtailed_wh

    pv_ac_to_load_wh = float(frame["PV_AC_To_Load"].sum())
    pv_ac_export_wh = float(frame["PV_AC_Export"].sum())
    pv_ac_to_battery_wh = float(frame["PV_AC_To_Battery"].sum())
    pv_inverter_loss_wh = float(frame["PV_Direct_Inverter_Loss"].sum())
    pv_ac_output_wh = pv_ac_to_load_wh + pv_ac_export_wh + pv_ac_to_battery_wh
    pv_inverter_residual_wh = (
        pv_dc_to_inverter_wh - pv_ac_output_wh - pv_inverter_loss_wh
    )
    if abs(pv_dc_residual_wh) > max(1e-5, pv_dc_wh * 1e-8):
        raise RuntimeError(f"{coupling} PV DC energy balance residual is {pv_dc_residual_wh:.6f} Wh")
    if abs(pv_inverter_residual_wh) > max(1e-5, pv_dc_to_inverter_wh * 1e-8):
        raise RuntimeError(
            f"{coupling} PV inverter energy balance residual is {pv_inverter_residual_wh:.6f} Wh"
        )
    if charge_wh <= 0.0:
        raise RuntimeError(f"{coupling} battery did not charge in the test profile")
    if discharge_wh <= 0.0:
        raise RuntimeError(f"{coupling} battery did not discharge in the test profile")

    # BREOS distinguishes normalized SOC within the usable temperature/SOH-
    # derated window from absolute SOC relative to SOH-adjusted nameplate.
    # Do not infer either by dividing stored Wh by nominal capacity.
    soc_window = frame["Battery_SOC_Normalized"].to_numpy(dtype=float)
    soc_absolute = frame["Battery_SOC_Absolute"].to_numpy(dtype=float)
    if (
        not np.isfinite(soc_window).all()
        or not np.isfinite(soc_absolute).all()
        or float(np.min(soc_window)) < -1e-8
        or float(np.max(soc_window)) > 1.0 + 1e-8
    ):
        raise RuntimeError(
            f"{coupling} SOC window state is invalid: "
            f"normalized range {float(np.min(soc_window)):.6f}–{float(np.max(soc_window)):.6f}"
        )
    if replacements:
        raise RuntimeError(f"{coupling} smoke case unexpectedly replaced the battery")

    return {
        "coupling": coupling,
        "steps": int(len(frame)),
        "pv_dc_generation_kwh": pv_dc_wh / 1000.0,
        "pv_dc_to_battery_kwh": pv_dc_to_battery_wh / 1000.0,
        "pv_dc_to_inverter_kwh": pv_dc_to_inverter_wh / 1000.0,
        "pv_dc_curtailed_kwh": pv_dc_curtailed_wh / 1000.0,
        "pv_inverter_ac_output_kwh": pv_ac_output_wh / 1000.0,
        "pv_ac_to_load_kwh": pv_ac_to_load_wh / 1000.0,
        "pv_ac_export_kwh": pv_ac_export_wh / 1000.0,
        "pv_ac_to_battery_kwh": pv_ac_to_battery_wh / 1000.0,
        "pv_dc_balance_residual_wh": pv_dc_residual_wh,
        "pv_inverter_balance_residual_wh": pv_inverter_residual_wh,
        "battery_charge_path_input_kwh": charge_wh / 1000.0,
        "battery_charge_path_side": "AC" if coupling == "ac" else "DC",
        "battery_ac_discharge_energy_kwh": discharge_wh / 1000.0,
        "soc_usable_window_min_pct": float(np.min(soc_window) * 100.0),
        "soc_usable_window_max_pct": float(np.max(soc_window) * 100.0),
        "soc_absolute_min_pct": float(np.min(soc_absolute) * 100.0),
        "soc_absolute_max_pct": float(np.max(soc_absolute) * 100.0),
        "soc_absolute_final_pct": float(soc_absolute[-1] * 100.0),
    }


def main() -> None:
    weather, load, battery_temperature = build_inputs()
    location = Location(latitude=49.5, longitude=17.1, tz="Europe/Prague", altitude=250)
    pv_dc = calculate_pv_production_dc(
        weather_data=weather,
        location=location,
        tilt=35.0,
        surface_azimuth=180.0,
        n_modules=9,
        pv_params=get_module("Suntech_STP550S_STC"),
        freq="h",
        solar_position="weather",
        temperature_model="faiman",
    )
    if len(pv_dc) != len(weather) or not np.isfinite(pv_dc.to_numpy(dtype=float)).all():
        raise RuntimeError("BREOS PV model returned invalid DC power values")
    if float(pv_dc.max()) <= 0.0:
        raise RuntimeError("BREOS PV model did not produce positive DC power")

    results = {
        "engine": "BREOS",
        "version": version("breos"),
        "weather": "synthetic 168-hour offline fixture; not a yield estimate",
        "pv_module": "Suntech_STP550S_STC",
        "pv_modules": 9,
        "pv_dc_peak_w": float(pv_dc.max()),
        "pv_dc_energy_kwh": float(pv_dc.sum() / 1000.0),
        "cases": [
            run_case(
                coupling="dc",
                pv_dc=pv_dc,
                load=load,
                battery_temperature=battery_temperature,
            ),
            run_case(
                coupling="ac",
                pv_dc=pv_dc,
                load=load,
                battery_temperature=battery_temperature,
            ),
        ],
        "status": "BREOS_WINDOWS_SMOKE_TEST_PASSED",
        "validation_status": "API_EXECUTION_ONLY_NOT_A_MODEL_VALIDATION",
    }
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
