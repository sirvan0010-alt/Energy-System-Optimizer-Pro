# SAM / PySAM proof of concept

This folder contains the first optional-engine execution proof-of-concept.

## Scope

- Uses the NLR PySAM package, pinned to `NLR-PySAM==8.0.0`.
- Runs SSC's detailed `Battery` compute module using the upstream
  `CustomGenerationBatteryResidential` default configuration.
- Supplies deterministic 8,760-step generation and custom-dispatch profiles.
- Checks that the native SSC engine executes and returns finite, complete SOC
  and round-trip-efficiency outputs.
- Runs on Windows in a separate GitHub Actions workflow. PySAM is **not** a
  mandatory ESO dependency.

## Run locally

Use a clean 64-bit CPython environment. PySAM 8.0.0 upstream metadata documents
Python 3.9–3.14 and Windows 10 x64 support.

```powershell
py -3.11 -m venv .venv-sam
.\.venv-sam\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r integrations/sam/requirements.txt
python integrations/sam/battery_smoke.py
```

The smoke test prints a JSON result. It does not use a network weather service.

## Important limitations

This is an engine-execution smoke test, **not** a physical accuracy benchmark.
The residential POC also checks that default bank capacity stays below 100 kWh and
charge/discharge power stays below 50 kW; unexpected defaults fail fast. It does not yet
align SAM's battery capacity, power limits, AC/DC boundary,
efficiencies, SOC bounds and initial SOC with ESO's `BatterySpec`. Those
parameters must be extracted from the instantiated SAM configuration and
mapped explicitly before comparing numerical trajectories.

The deterministic profile follows the upstream PySAM custom-dispatch example.
SAM's dispatch sign convention is negative for charging and positive for
discharging. Do not treat the profile as a recommended real operating schedule.

Next steps:
1. Run this workflow on Windows and capture the exact package/SSC versions.
2. Export all relevant SAM battery inputs and outputs into a machine-readable
   fixture.
3. Build an ESO comparison using matched nominal/usable capacity, power limits,
   efficiencies, SOC bounds, initial SOC and timestep.
4. Only then add a normalized ESO adapter; keep PySAM optional.


## Diagnostic comparison with ESO

The Windows workflow also runs `compare_eso_battery.py`. It supplies the same
hourly PV and load profiles to ESO and SAM, matches the AC-connected capacity,
power limits, SOC window and initial SOC, then reports MAE, RMSE and maximum SOC
deviation.

Important: ESO's one-way charge/discharge efficiencies are temporarily mapped
as the square root of the SAM run's average round-trip efficiency. This is a
calibrated first-order approximation. The comparison is **diagnostic only**,
not independent validation and not a pass/fail accuracy gate. It helps expose
how far ESO's constant-efficiency SOC model differs from SAM's richer battery
model under a fixed profile.


## PVWatts V8 execution proof

`pvwatts_smoke.py` runs the PVWatts V8 compute module with a deterministic
8,760-hour in-memory weather dictionary. It checks finite hourly AC/DC outputs
and a positive annual AC energy result. The synthetic weather is deliberately
not a real climate record; this test proves API and native-engine execution
only. It must not be used for a real production estimate or model-accuracy
comparison. A real PV benchmark will use the same pinned TMY/EPW or measured
hourly weather data in SAM and ESO.
