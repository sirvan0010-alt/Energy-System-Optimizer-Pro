"""Compare ESO/pvlib PVWatts with SAM PVWatts V8 on the same ERA5 TMY.

This is a diagnostic cross-engine comparison, not an accuracy acceptance test.
Differences can arise from transposition, cell-temperature and inverter details.
"""
from __future__ import annotations

import json
import math
import sys
from importlib.metadata import version
from pathlib import Path
from statistics import correlation, mean

import pandas as pd
import PySAM.Pvwattsv8 as Pvwattsv8

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from eso.pv import PVSystemSpec, simulate_pv_pvwatts
from eso.pvgis import parse_pvgis_tmy


def load_era5_tmy():
    archive = ROOT / "data" / "reference" / "pvgis_tmy_prostejov_era5_2026-12-05"
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    raw = "".join(
        path.read_text(encoding="utf-8")
        for path in sorted(archive.glob("raw_response.json.part*"))
    )
    if len(raw) != manifest["payload_characters"]:
        raise RuntimeError("Archived ERA5 TMY length does not match manifest")
    return parse_pvgis_tmy(json.loads(raw)), manifest


def build_sam_weather(tmy):
    # PVWatts weather input uses local standard time. The PVGIS irradiance
    # timestamp is UTC source-hour + offset. ERA5's -30 min plus CET +1 h
    # gives minute 30 in local standard time. No DST is applied to TMY.
    irradiance_times = pd.DatetimeIndex(tmy.tmy_timestamps_utc) + pd.to_timedelta(
        tmy.irradiance_time_offset_seconds, unit="s"
    )
    local_standard_times = irradiance_times + pd.Timedelta(hours=1)
    if not all(stamp.minute == 30 and stamp.second == 0 for stamp in local_standard_times):
        raise RuntimeError("ERA5 PVGIS time offset did not map to half-hour local standard time")

    def complete(values, field):
        if any(value is None for value in values):
            raise RuntimeError(f"SAM fixture contains missing {field} values")
        return [float(value) for value in values]

    return {
        "lat": 49.47,
        "lon": 17.11,
        "tz": 1,
        "elev": 230,
        "year": [stamp.year for stamp in local_standard_times],
        "month": [stamp.month for stamp in local_standard_times],
        "day": [stamp.day for stamp in local_standard_times],
        "hour": [stamp.hour for stamp in local_standard_times],
        "minute": [stamp.minute for stamp in local_standard_times],
        "dn": complete(tmy.dni_w_m2, "DNI"),
        "df": complete(tmy.dhi_w_m2, "DHI"),
        "gh": complete(tmy.ghi_w_m2, "GHI"),
        "tdry": complete(tmy.temperature_c, "dry-bulb temperature"),
        "wspd": complete(tmy.wind_speed_m_s, "wind speed"),
    }


def main() -> None:
    tmy, manifest = load_era5_tmy()
    weather = build_sam_weather(tmy)

    # Same DC capacity, DC/AC ratio, tilt, azimuth, albedo and aggregate losses.
    dc_capacity_kw = 5.0
    dc_ac_ratio = 1.2
    ac_capacity_kw = dc_capacity_kw / dc_ac_ratio
    pvlib_spec = PVSystemSpec(
        latitude_deg=49.47,
        longitude_deg=17.11,
        elevation_m=230.0,
        dc_capacity_kwp=dc_capacity_kw,
        ac_capacity_kw=ac_capacity_kw,
        surface_tilt_deg=35.0,
        surface_azimuth_deg=180.0,
        dc_system_loss_fraction=0.14,
        inverter_efficiency_nominal=0.96,
        inverter_efficiency_reference=0.9637,
        # Close-mount SAPM coefficients are a closer roof-mount comparison
        # than the generic open-rack defaults; still not identical to SAM.
        sapm_temperature_a=-2.98,
        sapm_temperature_b=-0.0471,
        sapm_delta_t_c=1.0,
    )
    pvlib_result = simulate_pv_pvwatts(tmy, pvlib_spec)
    pvlib_ac = [float(value) for value in pvlib_result.hourly["ac_power_w"]]

    model = Pvwattsv8.default("PVWattsNone")
    model.SolarResource.assign(
        {
            "solar_resource_data": weather,
            "use_wf_albedo": 0,
            "albedo": [0.2],
        }
    )
    model.SystemDesign.assign(
        {
            "system_capacity": dc_capacity_kw,
            "array_type": 1,
            "tilt": 35.0,
            "azimuth": 180.0,
            "losses": 14.0,
            "module_type": 0,
            "dc_ac_ratio": dc_ac_ratio,
            "gcr": 0.4,
            "inv_eff": 96.0,
        }
    )
    model.execute(0)
    sam_output = model.Outputs.export()
    sam_ac = [float(value) for value in sam_output["ac"]]
    sam_dc = [float(value) for value in sam_output["dc"]]
    sam_annual = float(sam_output["ac_annual"])
    if len(sam_ac) != 8760 or len(pvlib_ac) != 8760 or len(sam_dc) != 8760:
        raise RuntimeError("Both engines must return 8,760 hourly samples")
    if not all(math.isfinite(value) for value in sam_ac + sam_dc + pvlib_ac):
        raise RuntimeError("Non-finite output from SAM or pvlib")

    errors = [pv - sam for pv, sam in zip(pvlib_ac, sam_ac)]
    absolute = [abs(value) for value in errors]
    try:
        hourly_correlation = correlation(pvlib_ac, sam_ac)
    except ZeroDivisionError:
        hourly_correlation = None
    sam_hourly_sum_kwh = sum(sam_ac) / 1000.0
    pvlib_hourly_sum_kwh = sum(pvlib_ac) / 1000.0
    result = {
        "benchmark": "PVGIS_ERA5_Prostejov_pvlib_vs_SAM_PVWattsV8",
        "classification": "DIAGNOSTIC_CROSS_ENGINE_COMPARISON_NOT_VALIDATION",
        "pysam_version": version("NLR-PySAM"),
        "pvlib_version": pvlib_result.pvlib_version,
        "weather_fixture": manifest["raw_payload_sha256"],
        "weather_source": "PVGIS 6 ERA5",
        "weather_rows": len(pvlib_ac),
        "time_alignment": {
            "source": "PVGIS UTC source-hour labels",
            "irradiance_offset": "-30:00.0",
            "sam_timezone_fixed_standard_offset_hours": 1,
            "sam_minute_field": 30,
            "dst_applied": False,
        },
        "system": {
            "dc_capacity_kw": dc_capacity_kw,
            "ac_capacity_kw": ac_capacity_kw,
            "dc_ac_ratio": dc_ac_ratio,
            "tilt_degrees": 35.0,
            "azimuth_degrees": 180.0,
            "aggregate_system_losses_percent": 14.0,
            "albedo": 0.2,
            "pvlib_temperature_model": "SAPM close-mount glass/glass (a=-2.98, b=-0.0471, deltaT=1 C)",
            "sam_array_type": "fixed roof mount",
            "sam_module_type": "standard",
        },
        "annual_ac_energy_kwh": {
            "pvlib": pvlib_result.annual_ac_energy_kwh,
            "sam": sam_annual,
            "sam_hourly_sum": sam_hourly_sum_kwh,
            "pvlib_hourly_sum": pvlib_hourly_sum_kwh,
            "difference_pvlib_minus_sam_kwh": pvlib_result.annual_ac_energy_kwh - sam_annual,
            "difference_percent_of_sam": (
                100.0 * (pvlib_result.annual_ac_energy_kwh - sam_annual) / sam_annual
                if sam_annual else None
            ),
        },
        "hourly_ac_power_error_w_pvlib_minus_sam": {
            "mae": mean(absolute),
            "rmse": math.sqrt(mean(value * value for value in errors)),
            "max_absolute": max(absolute),
            "mean_signed": mean(errors),
            "correlation": hourly_correlation,
        },
        "peak_ac_power_w": {
            "pvlib": max(pvlib_ac),
            "sam": max(sam_ac),
        },
        "interpretation": (
            "The input weather, orientation, nameplate capacity, DC/AC ratio, "
            "albedo and aggregate losses are aligned. Transposition, thermal, "
            "effective-irradiance and inverter implementations are not assumed "
            "identical. Do not calibrate one engine to the other or claim accuracy "
            "from agreement alone; define independent analytical and measured-data "
            "acceptance cases first."
        ),
        "status": "COMPARISON_COMPLETED_REQUIRES_ENGINEERING_REVIEW",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
