# SAM / PySAM proof-of-concept results

**Date:** 2026-12-05

## Corrected residential custom-dispatch run — successful

- Workflow: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449579586
- Job ID: `145447633532`
- Code snapshot: `73ca332a0ddccc30d9b88efe1f6eed0c7ffc7ffe`
- Runner: Microsoft Windows Server 2025 x64
- Python: CPython 3.11.9 x64
- Package: NLR-PySAM 8.0.0
- Configuration: `CustomGenerationBatteryResidential`
- Dispatch mode: `batt_dispatch_choice=2` (InputBatteryPower)
- Result: PASS — SSC Battery executed and both charge and discharge changed SOC; the comparison script also completed.

## SAM parameters and output

| Parameter / result | Value | Unit |
|---|---:|---|
| Nominal bank capacity | 12.4564 | kWh |
| Maximum AC charge power | 5.19017 | kW |
| Maximum AC discharge power | 4.78326 | kW |
| Battery connection | AC-connected | — |
| Chemistry code | 1 (Li-ion) | — |
| Initial SOC | 50 | % |
| Minimum / maximum SOC | 30 / 95 | % |
| Observed SAM SOC range | 30.00015–84.03766 | % |
| Average round-trip efficiency | 91.79930 | % |
| SOC samples | 8,760 | hourly samples |

## Diagnostic SAM-versus-ESO SOC comparison

Both models receive the same 8,760 hourly PV and load profiles. SAM receives the matching prescribed battery power schedule. ESO's capacity, AC power limits, SOC bounds and initial SOC are mapped from the SAM instance.

| Metric | Result |
|---|---:|
| SOC mean absolute error (MAE) | 0.69193 percentage points |
| SOC root mean square error (RMSE) | 1.06269 percentage points |
| Maximum absolute SOC deviation | 3.27052 percentage points |
| Mean signed deviation (ESO − SAM) | -0.69193 percentage points |
| ESO observed SOC range | 30.0–80.76714 % |

Fixture totals over the repeated 365-day profile:
- PV generation: 2,920 kWh
- Electric load: 2,920 kWh
- Commanded battery charge: 1,460 kWh
- Commanded battery discharge: 1,460 kWh
- ESO actual charge: 1,460 kWh
- ESO actual discharge: 1,342.66 kWh

The ESO one-way charge and discharge efficiencies were both set to `sqrt(0.917993)` = 0.95812, derived from the SAM run's average round-trip efficiency.

## Interpretation and limitations

This is a **calibrated diagnostic**, not independent validation:
- The ESO efficiency was derived from SAM's own reported average round-trip efficiency. Therefore, the close SOC match cannot be used to claim that ESO independently predicts battery efficiency.
- The comparison does show that, under the same AC-side time series and prescribed schedule, ESO's simple SOC accounting can track the SAM trajectory closely after this average-efficiency mapping.
- The maximum 3.27 percentage-point deviation and the difference in total discharged energy show where the simple constant-efficiency model still differs.
- The result is specific to this one residential default configuration, fixed 20 °C battery room temperature, hourly timestep and repeated daily schedule. It is not a universal battery performance result.
- A true validation requires independently specified charge/discharge efficiencies or measured product data, plus a second case covering different C-rates, SOC windows, temperature and dispatch patterns.

## Important dispatch-mode correction

The current PySAM 8.0.0 documentation states that `batt_custom_dispatch` is required with `batt_dispatch_choice=2` (InputBatteryPower). Choice 3 is ManualDispatch and uses separate `dispatch_manual_*` schedule fields.

Earlier scripts used choice 3 while setting `batt_custom_dispatch`; those earlier SOC/RTE results and the 42.02 percentage-point SOC deviation are invalid as a comparison of the intended schedule. They are explicitly superseded by the corrected run above.

Source: https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html

## Earlier utility-scale attempt — superseded

An even earlier smoke run used `CustomGenerationBatterySingleOwner` and exported 240,000 kWh capacity with tens of MW of power. It proved only that the engine could execute; it was not a household case and is not used in the results above.

## Next benchmark gate

Before making an engine-selection decision:
1. Add an independent efficiency case based on manufacturer data or independently specified model inputs, not SAM's output RTE.
2. Repeat with at least two SOC windows, different charge/discharge C-rates and more than one ambient temperature.
3. Compare energy flows and energy-balance residuals, not only SOC.
4. Freeze acceptance thresholds before running the expanded cases.
5. Keep SAM optional and preserve ESO's lightweight core.


## Additional SAM energy-flow diagnostics

A subsequent successful workflow run with the expanded diagnostic output recorded:
- SAM annual charge energy: 1,457.7505 kWh
- SAM annual discharge energy: 1,338.2048 kWh
- SAM annual battery energy loss: 119.5457 kWh
- SAM AC battery power range: −0.99904 to +1.00000 kW
- Mean AC power during charge-command intervals: −0.66564 kW
- Mean AC power during discharge-command intervals: +0.61105 kW

This confirms the negative=charge / positive=discharge sign convention for this test run and that the prescribed schedule is actually moving energy in both directions. The SAM and ESO energy totals are close but not identical: ESO charge 1,460.0 kWh and discharge 1,342.6568 kWh. This difference is consistent with the models' different time-step/state/efficiency treatment and should be investigated in the expanded benchmark.

The output's `average_battery_conversion_efficiency_percent` was 91.7993% for this case, equal to the reported average round-trip efficiency. Do not interpret that field as a separate one-way efficiency.
