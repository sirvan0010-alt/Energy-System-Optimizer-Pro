# BREOS 0.8.1 Windows POC results — 2026-12-05

## Result

**Windows API smoke test and enhanced PV energy-boundary checks: PASS.** This is an execution/compatibility test, not a physical-model validation or a comparison against SAM/ESO.

- Initial API smoke commit: `95db67473aebd5c6202ce35821ba65d61e5dc206`
- Enhanced energy-boundary test commit: `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4`
- Enhanced GitHub Actions run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47451735074
- Enhanced job: `145454965580` (`breos-windows`)
- Initial API smoke run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47451521319
- Runner: Windows Server 2025 x64
- Python: CPython 3.11.9 x64
- BREOS: 0.8.1
- Installed core dependencies in that run: NumPy 2.4.6, pandas 3.1.2, pvlib 0.15.2, SciPy 1.17.1, threadpoolctl 3.8.0
- Network access during simulation: none; all weather/load inputs were generated locally.

## Test case

- 168 hourly steps (7 days), synthetic deterministic weather and household load.
- Location metadata: 49.5° N, 17.1° E, Europe/Prague.
- PV array: 9 × Suntech_STP550S_STC (catalogue rating 550 W/module), fixed 35° tilt, south-facing.
- Battery: 12 kWh nominal, SOC window 10–90%, 0.5 C power limit, 95% charge and discharge efficiencies.
- PV inverter: 4 kW AC rating, 96% nominal efficiency.
- AC-coupled battery inverter: 3 kW AC rating, 96% nominal efficiency.
- Battery replacement disabled for this short smoke case.

Synthetic data are deliberately only a software execution fixture. The generated energy is not a forecast or yield estimate for Prostějov or another real site.

## Enhanced run results

The enhanced run reports PV flows at their actual electrical boundaries. All values below cover the same synthetic 168-hour profile.

| Metric | DC-coupled | AC-coupled |
|---|---:|---:|
| PV DC generation | 132.4154 kWh | 132.4154 kWh |
| PV DC routed to battery | 70.8631 kWh | 0 kWh |
| PV AC routed to battery | 0 kWh | 73.9842 kWh |
| PV DC routed to PV inverter | 61.5523 kWh | 132.4154 kWh |
| PV inverter AC output | 58.4135 kWh | 127.0238 kWh |
| PV AC to household load | 45.8609 kWh | 45.7687 kWh |
| PV AC export | 12.5526 kWh | 7.2709 kWh |
| Battery AC energy delivered to load | 63.0604 kWh | 63.3617 kWh |
| Absolute SOC minimum / maximum | 10.00% / 90.00% | 10.00% / 90.00% |
| Absolute SOC final | 24.4429% | 24.5386% |

The PV-to-battery input figures are measured at different electrical boundaries: DC-side before the shared hybrid inverter in the DC case, and AC-side before the separate battery inverter in the AC case. They are **not directly comparable** and must not be interpreted as a relative efficiency result.

The lower PV inverter AC output in the DC-coupled case is expected from the topology: 70.86 kWh is sent from PV DC directly to the battery and bypasses the PV inverter. In the AC-coupled case all PV DC passes through the PV inverter, and 73.98 kWh of its AC output then enters the battery inverter.

### Energy-balance checks

| Residual | DC-coupled | AC-coupled |
|---|---:|---:|
| PV DC balance residual | 7.28 × 10⁻¹² Wh | 0 Wh |
| PV inverter balance residual | −2.42 × 10⁻¹⁰ Wh | 1.18 × 10⁻¹¹ Wh |

The checks are:
- PV DC generation = DC to battery + DC to PV inverter + DC curtailed.
- PV inverter DC input = AC to load + AC export + AC to battery + PV inverter conversion loss.

Residuals are at floating-point round-off scale for this test case. This validates the tested ledger identities for this fixture; it does not validate the underlying PV or battery physics against independent measurements.

The initial seven-day smoke run observed 132.4154 kWh of PV DC production and 2,868.58 W peak DC power. These values have no site-yield meaning.

## Follow-up correction and current status

The first smoke script incorrectly tried to infer SOC by dividing stored Wh by nominal capacity. The assertion was corrected to use BREOS's explicit `Battery_SOC_Normalized` and `Battery_SOC_Absolute` outputs. The corrected smoke test passed.

The subsequent energy-boundary reconciliation in commit `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4` also passed on Windows Server 2025 x64 / Python 3.11.9 with BREOS 0.8.1. Both DC and AC coupling cases passed the two energy-balance assertions.

## What this proves — and what it does not

Proven:
- BREOS 0.8.1 installs on the selected Windows x64 / Python 3.11.9 runner.
- Its PV calculation API executes on local synthetic weather.
- Its battery simulation API executes for both DC- and AC-coupled configurations.
- The smoke case charges and discharges the battery and returns finite state/flow values.

Not proven:
- PV yield accuracy for any real location.
- Agreement with SAM, ESO or measured data.
- Accuracy of battery efficiencies, thermal behaviour, ageing or degradation.
- Long-term performance, optimizer quality or Windows desktop bundling suitability.
- Compatibility with ESO's Python 3.10 minimum. BREOS requires Python >=3.11.5, so it remains an optional isolated engine.

## Next benchmark

Use one pinned, provenance-recorded TMY/EPW weather file and one identical hourly load series for SAM, BREOS and any future ESO PV adapter. Record units, timezone, timestamp basis, leap-year handling, module/inverter parameters, losses and coupling topology. Compare per-step energy flows and balance residuals; do not compare only annual aggregate kWh.
