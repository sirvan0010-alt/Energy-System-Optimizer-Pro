# SAM / PySAM proof-of-concept results

**Date:** 2026-12-05  
**Successful residential workflow:** [Optional SAM PySAM smoke test](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449235918)  
**Job ID:** `145446461519`  
**Code snapshot:** `12e31ee8b4b1d3440a6ce4c0d08c27ff1a09efff`  
**Runner:** Microsoft Windows Server 2025 x64  
**Python:** CPython 3.11.9 x64  
**Package:** NLR-PySAM 8.0.0  
**Result:** PASS — native SSC Battery executed and returned all 8,760 hourly SOC values.

## Residential battery parameters returned by SAM

| Parameter | Value | Unit |
|---|---:|---|
| Configuration | CustomGenerationBatteryResidential | — |
| Nominal bank capacity | 12.4564 | kWh |
| Maximum AC charge power | 5.19017 | kW |
| Maximum AC discharge power | 4.78326 | kW |
| Battery connection | AC-connected | — |
| Chemistry code | 1 (Li-ion) | — |
| AC-to-DC efficiency setting | 96 | % |
| DC-to-AC efficiency setting | 96 | % |
| Initial SOC | 50 | % |
| Minimum SOC | 30 | % |
| Maximum SOC | 95 | % |
| SOC minimum observed | 30.0013 | % |
| SOC maximum observed | 73.9581 | % |
| Average round-trip efficiency | 93.1349 | % |
| Maximum reported cycles | 160 | cycles |
| SOC samples | 8,760 | hourly samples |

Sources for PySAM variable units and definitions:
- https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html

## What this proves

- NLR-PySAM 8.0.0 installs on Windows Server 2025 x64 under CPython 3.11.
- Native SSC Battery executes with a household-scale default configuration.
- The model returns a full 8,760-step SOC trajectory.
- The relevant AC-side capacity, charge/discharge power, SOC bounds, initial SOC and chemistry code can be exported from the instantiated SAM model.
- PySAM can remain an optional dependency; ESO's core requirements were not changed.

## Earlier utility-scale attempt — superseded

An earlier successful smoke run used `CustomGenerationBatterySingleOwner`. It exported 240,000 kWh capacity and tens of MW of power. That configuration was utility scale and unsuitable as a household reference. It is retained only as evidence of initial engine execution; its numeric results are superseded by the residential run above.

The first residential attempt failed because the generated guardrail code contained literal newline escape sequences. This was fixed before the successful run recorded above.

## What this does not prove

- No numerical accuracy comparison against ESO has yet been performed.
- The observed 93.1349% is specific to this SAM default configuration and prescribed dispatch, not a universal battery efficiency or a product guarantee.
- The battery's internal electrochemical model is richer than ESO's current constant-efficiency model.
- The GitHub runner is Windows Server 2025; a user-facing Windows 10/11 packaged application still needs its own installer/runtime test.

## Next benchmark gate

Use the exported SAM parameters to define an identical AC-side hourly fixture for SAM and ESO:
- 12.4564 kWh nominal capacity;
- 5.19017 kW maximum charge and 4.78326 kW maximum discharge;
- AC-connected battery;
- 30–95% SOC limits and 50% initial SOC;
- same one-hour timestamps, PV and load profiles;
- explicit efficiency mapping and documented approximation.

Report MAE, RMSE and maximum SOC deviation, integrated charge/discharge energy differences and energy-balance residuals. Set diagnostic acceptance criteria before running. Because the current ESO model uses constant efficiencies, any parameter mapping from SAM's average round-trip efficiency is an approximation and must not be presented as independent validation.


## Dispatch-mode correction — important

A source check against the current PySAM 8.0.0 Battery documentation found that `batt_custom_dispatch` is required when `batt_dispatch_choice=2` (InputBatteryPower). Choice `3` is ManualDispatch and uses separate `dispatch_manual_*` schedule fields. The earlier smoke/diagnostic scripts set choice 3 while supplying `batt_custom_dispatch`; therefore the prescribed hourly power schedule was not guaranteed to be applied.

Consequences:
- The earlier residential run still proves that the native SSC Battery module installs and executes, and its exported default capacity/power/SOC configuration is useful.
- Its reported SOC trajectory and average RTE must **not** be treated as results for the intended custom power schedule.
- The earlier SAM-vs-ESO comparison (MAE 42.02 SOC percentage points) is invalid as a model comparison because SAM was not demonstrably following the same dispatch schedule as ESO. Do not use that metric as evidence of model inaccuracy.

The scripts have been corrected to use `batt_dispatch_choice=2`, and the smoke test now fails unless the SOC trajectory shows both charging and discharging movement around the 50% initial SOC. The corrected Windows workflow must pass and its output must be inspected before publishing any dispatch/efficiency comparison.

Primary source: https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html
