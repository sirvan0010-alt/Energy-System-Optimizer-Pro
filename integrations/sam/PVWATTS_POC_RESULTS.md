# PVWatts V8 smoke-test result

**Date:** 2026-12-05  
**Workflow:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449950924  
**Job ID:** `145448883580`  
**Code snapshot:** `d6ed540f671208069a14fce014fb3430d9c2f80b`  
**Runner:** Windows Server 2025 x64  
**Python:** CPython 3.11.9 x64  
**Package:** NLR-PySAM 8.0.0  
**Result:** PASS — PVWatts V8 executed and returned 8,760 finite hourly AC/DC values.

## Inputs

- Configuration: `PVWattsNone`
- System DC nameplate: 5.0 kW
- Array: fixed roof mount
- Tilt: 35°
- Azimuth: 180° (south)
- System losses: 14%
- DC/AC ratio: 1.2
- Inverter efficiency: 96%
- Weather: deterministic synthetic 8,760-hour in-memory profile
- Metadata: latitude 49.5°, longitude 17.1°, UTC offset +1, elevation 250 m

The weather dictionary included timestamp arrays plus DNI, DHI, GHI, dry-bulb temperature and wind speed. No external weather API or weather file was used.

## Outputs

| Metric | Value | Unit |
|---|---:|---|
| Hourly samples | 8,760 | hours |
| Annual AC energy | 4,369.3914 | kWh |
| Sum of hourly AC output | 4,369.3914 | kWh |
| Difference (hourly sum − annual output) | 0.0000 | kWh |
| Peak AC power | 3,701.195 | W |
| Peak DC power | 3,857.707 | W |

## Interpretation

This proves:
- PySAM's PVWatts V8 module installs and runs on the tested Windows x64 environment.
- The module accepts an in-memory hourly weather dictionary, including timestamps and weather series.
- Hourly AC output integrates exactly to the module's annual AC output for this case.

It does **not** prove:
- the synthetic profile represents real climate at the stated coordinates;
- the 4,369 kWh output is a valid yield estimate for Prostějov or any other location;
- PVWatts matches ESO or measured PV production;
- a user-facing Windows 10/11 packaged application is ready.

Do not use the synthetic result for system sizing, yield estimates or financial calculations.

## Next gate

Pin a real TMY/EPW or measured hourly weather series, preserve its provenance and timezone, and pass the exact same weather, array orientation, module/system parameters and losses to SAM and the ESO PV model. Compare hourly DC/AC power and integrated annual energy before choosing a production PV adapter.
