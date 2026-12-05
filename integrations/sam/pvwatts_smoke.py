"""Deterministic 8,760-hour PVWatts V8 smoke test using in-memory weather data.

The synthetic resource profile is for software execution and input/output
plumbing only. It is not representative climate data and must not be used for
a real PV yield estimate or model-accuracy claim.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta
from importlib.metadata import version

import PySAM.Pvwattsv8 as Pvwattsv8


def build_synthetic_weather() -> dict[str, object]:
    start = datetime(2021, 1, 1)
    count = 8760
    data: dict[str, object] = {
        "lat": 49.5,
        "lon": 17.1,
        "tz": 1,
        "elev": 250,
        "year": [],
        "month": [],
        "day": [],
        "hour": [],
        "minute": [30] * count,
        "dn": [],
        "df": [],
        "gh": [],
        "tdry": [],
        "wspd": [],
    }

    for index in range(count):
        current = start + timedelta(hours=index)
        day_of_year = current.timetuple().tm_yday
        hour_center = current.hour + 0.5

        # Smooth deterministic daylight and seasonal envelope. These are
        # synthetic values, not an astronomical or meteorological data set.
        daylight = max(
            0.0,
            math.sin(math.pi * (hour_center - 6.0) / 12.0),
        )
        seasonal = 0.25 + 0.75 * max(
            0.0,
            math.cos(2.0 * math.pi * (day_of_year - 172.0) / 365.0),
        )
        dni = 850.0 * seasonal * daylight
        dhi = 110.0 * seasonal * daylight
        ghi = 0.72 * dni + dhi
        temperature = (
            7.0
            + 10.0 * seasonal
            + 4.0 * math.sin(2.0 * math.pi * (hour_center - 14.0) / 24.0)
        )

        data["year"].append(current.year)
        data["month"].append(current.month)
        data["day"].append(current.day)
        data["hour"].append(current.hour)
        data["dn"].append(dni)
        data["df"].append(dhi)
        data["gh"].append(ghi)
        data["tdry"].append(temperature)
        data["wspd"].append(2.5)

    return data


def main() -> None:
    weather = build_synthetic_weather()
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
            "system_capacity": 5.0,
            "array_type": 1,
            "tilt": 35.0,
            "azimuth": 180.0,
            "losses": 14.0,
            "module_type": 0,
            "dc_ac_ratio": 1.2,
            "gcr": 0.4,
            "inv_eff": 96.0,
        }
    )
    model.execute(0)

    output = model.Outputs.export()
    ac = tuple(float(value) for value in output["ac"])
    dc = tuple(float(value) for value in output["dc"])
    annual_ac_kwh = float(output["ac_annual"])
    if len(ac) != 8760 or len(dc) != 8760:
        raise RuntimeError("PVWatts must return 8,760 hourly AC and DC samples")
    if not all(math.isfinite(value) for value in ac + dc):
        raise RuntimeError("PVWatts returned non-finite power values")
    if annual_ac_kwh <= 0 or max(ac) <= 0 or max(dc) <= 0:
        raise RuntimeError("Synthetic weather did not produce positive PV output")

    hourly_ac_energy_kwh = sum(ac) / 1000.0
    result = {
        "engine": "NLR PySAM / SSC Pvwattsv8",
        "pysam_version": version("NLR-PySAM"),
        "configuration": "PVWattsNone",
        "system_capacity_kw_dc": 5.0,
        "array_type": "fixed_roof_mount",
        "tilt_degrees": 35.0,
        "azimuth_degrees": 180.0,
        "weather": "synthetic deterministic profile; not suitable for yield estimates",
        "weather_location_metadata": {
            "latitude": weather["lat"],
            "longitude": weather["lon"],
            "timezone_utc_offset": weather["tz"],
            "elevation_m": weather["elev"],
        },
        "steps": len(ac),
        "timestep_hours": 1,
        "annual_ac_energy_kwh": annual_ac_kwh,
        "hourly_ac_sum_kwh": hourly_ac_energy_kwh,
        "hourly_ac_sum_minus_annual_kwh": hourly_ac_energy_kwh - annual_ac_kwh,
        "peak_ac_power_w": max(ac),
        "peak_dc_power_w": max(dc),
        "status": "PVWATTS_SMOKE_TEST_PASSED",
        "validation_status": "SYNTHETIC_WEATHER_ONLY_NOT_A_YIELD_BENCHMARK",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
