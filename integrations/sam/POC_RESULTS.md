# Initial SAM / PySAM smoke-test result

**Date:** 2026-12-05  
**Workflow:** [Optional SAM PySAM smoke test](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47448895847)  
**Job:** `pysam-windows`  
**Job ID:** `145445311083`  
**Code snapshot:** `563be7e7c74bc05f5131c488021e4ef31428912e`  
**Runner:** Microsoft Windows Server 2025, windows-2025-vs2026  
**Python:** CPython 3.11.9, x64  
**Package:** NLR-PySAM 8.0.0  
**Result:** PASS — package installed, SSC Battery executed and returned all 8,760 SOC samples.

## Observed output

| Metric | Value | Unit |
|---|---:|---|
| SOC samples | 8,760 | hourly samples |
| Minimum SOC | 15.0567 | % |
| Maximum SOC | 55.0172 | % |
| Average battery round-trip efficiency | 94.5673 | % |
| Maximum reported cycles | 364 | cycles |

The first run's JSON field names mistakenly labelled SOC and efficiency as fractions. The numerical values were not fractions: PySAM's official Battery documentation defines `batt_SOC` and `average_battery_roundtrip_efficiency` in percent. The follow-up script commit renames these fields with explicit `_percent` suffixes and captures key model inputs. This is a reporting-label correction, not a change to the model calculation.

Sources for units:
- https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html

## What this proves

- NLR-PySAM 8.0.0 installs on a current Windows x64 GitHub runner under CPython 3.11.
- Native SSC Battery can execute in a separate optional environment.
- A full 8,760-step input and output trajectory can be processed.
- ESO does not need to add PySAM to its mandatory runtime dependencies.

## What this does not prove

- No accuracy comparison against ESO has been performed.
- No equivalence of capacity, power limits, AC/DC coupling, SOC bounds, initial SOC, dispatch or thermal assumptions has been established.
- The observed 94.5673% is a result for the chosen SAM default configuration and prescribed dispatch, not a universal battery efficiency or a validated product characteristic.
- The workflow runner is Windows Server 2025; a user-facing Windows 10/11 packaged application still needs its own installer/runtime test.

## Next gate

Use the follow-up script to export the actual SAM battery parameters, map them to ESO `BatterySpec`, define a fixed prescribed charge/discharge fixture, and compare SOC and energy flows at identical boundaries. Set error thresholds before the numerical run.
