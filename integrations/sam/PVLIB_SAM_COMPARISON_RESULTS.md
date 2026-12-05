# pvlib ↔ SAM PVWatts V8 comparison — Prostějov ERA5 TMY

**Status:** diagnostic cross-engine comparison completed on Windows; **not** an independent accuracy validation or a certified yield estimate.

- GitHub Actions run: [47519335430](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47519335430)
- PySAM: 8.0.0
- pvlib: 0.16.1
- Weather: archived PVGIS 6 ERA5 TMY, 8,760 hours
- Weather SHA-256: `5e107d595762baadf30711fd9dade69300fbeaaffb9ec1b8cf4379fe54f1ecdd`
- Location: 49.47° N, 17.11° E (reference point, not a roof survey)

## Common system and time mapping

| Parameter | Value |
|---|---:|
| DC nameplate | 5.0 kWp |
| AC nameplate | 4.1667 kW |
| DC/AC ratio | 1.2 |
| Tilt / azimuth | 35° / 180° |
| Aggregate losses | 14% |
| Albedo | 0.20 |
| SAM array / module | Fixed roof mount / standard |
| PVGIS irradiance offset | -30 minutes |
| SAM timezone | Fixed standard UTC+1 |
| SAM minute field | 30 |
| DST | Not applied |

The ERA5 irradiance timestamp is the canonical PVGIS TMY UTC label minus 30 minutes. Adding the fixed CET standard offset gives the SAM local-standard-time row at minute 30. The canonical synthetic non-leap year is used for both engines; historical source-year switches are provenance only.

## Variant A — Hay-Davies + SAPM close-mount

| Metric | pvlib | SAM PVWatts V8 |
|---|---:|---:|
| Annual AC energy | 5,533.81 kWh | 5,844.03 kWh |
| Peak AC power | 3,740.71 W | 4,146.19 W |

- Difference pvlib − SAM: **−310.22 kWh (−5.3083%)**
- Hourly AC MAE: 47.28 W
- Hourly AC RMSE: 92.82 W
- Maximum absolute hourly difference: 406.26 W
- Hourly correlation: 0.999360

pvlib used Hay-Davies transposition and SAPM close-mount glass/glass coefficients (a=-2.98, b=-0.0471, deltaT=1 °C).

## Variant B — Perez + SAM-NOCT

| Metric | pvlib | SAM PVWatts V8 |
|---|---:|---:|
| Annual AC energy | 5,960.54 kWh | 5,844.03 kWh |
| Peak AC power | 4,166.67 W | 4,146.19 W |

- Difference pvlib − SAM: **+116.51 kWh (+1.9937%)**
- Hourly AC MAE: 14.84 W
- Hourly AC RMSE: 27.92 W
- Maximum absolute hourly difference: 235.55 W
- Mean signed hourly difference: +13.30 W
- Hourly correlation: 0.999734

Intermediate comparisons:
- Cell-temperature MAE: 0.0914 °C; RMSE: 0.1881 °C; maximum absolute difference: 2.094 °C.
- DC-power MAE: 13.94 W; RMSE: 26.65 W; maximum absolute difference: 238.90 W.

pvlib used Perez 1990 transposition and `noct_sam` with NOCT 49 °C, module efficiency 0.19, transmittance-absorptance 0.9, array height 1 and mounting standoff 4 in. SAM used fixed roof mount and standard module type.

## Interpretation

Matching the broad model families reduced the annual-energy discrepancy from about 5.31% to about 1.99%, and reduced hourly AC RMSE from about 92.8 W to 27.9 W. The cell-temperature comparison is close, but residual differences remain in irradiance transposition/effective irradiance, module behavior, losses and inverter implementation. SAM and pvlib do not use identical internal algorithms or parameter semantics.

**Do not calibrate pvlib to SAM merely to force agreement.** SAM is a reference engine, not ground truth. The next validation gates are independent analytical sun/POA cases, transparent loss decomposition, published module/inverter parameters and eventually measured plant data. Until those pass, the output remains a screening estimate.
