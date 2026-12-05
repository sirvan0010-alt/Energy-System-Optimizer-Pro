# Review reconciliation and execution decisions — 2026-12-05

**Repository:** `sirvan0010-alt/Energy-System-Optimizer-Pro`  
**Branch:** `feat/multi-technology-storage-core`  
**Code changes made during reconciliation:**  
- `b1ae7a872d2b1bb69f2333d799d88fb97b4344f2` — optimizer now accepts an optional configured system template and passes grid, weather and timestep inputs through.
- `fa17745f4e72f2074a19f2b93539bbee516d1d91` — tests for optimizer thermal-source passthrough and explicit unmet heat when no source is configured.
- `600cc40209912293b8cd18eeb985c18d3416777e` — deterministic randomized 1,000-scenario energy-balance test.

This document reconciles external reviews against the live repository. A review of an incomplete file bundle is not evidence that a file is absent from GitHub.

## 1. Claude review: accepted, corrected and deferred findings

| Claude finding | Live repository evidence | Decision |
|---|---|---|
| BREOS should be REFERENCE_ONLY, not ADAPT | BREOS has a Windows smoke/accounting POC, but no independent physics validation; Python >=3.11.5 and higher-level workflow API remain constraints. | ACCEPT. REFERENCE_ONLY. No core dependency. |
| Modelica Buildings should be REFERENCE_ONLY until a Windows FMU runs | No ESO FMU POC exists. Source-level review alone does not prove deployability. | ACCEPT. REFERENCE_ONLY. |
| A product-owned multi-node water tank is missing | Current water model is single-node; stratified model remains planned. | ACCEPT. Make own ESO model the product priority; EnergyPlus is only a reference oracle. |
| ~2% PV comparison has no source in the bundle | The live repo contains `integrations/sam/PVLIB_SAM_COMPARISON_RESULTS.md/.json` and the script `compare_pvlib_sam.py`. | CORRECT THE REVIEW: the data exists in GitHub but was omitted from Claude's bundle. It is a diagnostic cross-engine result, not independent validation. |
| EnergyPlus node maximum needs confirmation | Current audit references a version-specific limit but it must be checked against the exact pinned EnergyPlus release before building fixtures. | KEEP AS UNVERIFIED UNTIL VERSION-SPECIFIC PRIMARY DOC CHECK. |
| Modelica Sand ~1,200 °C not independently verified | The current audit itself notes this comes from supplied review notes. | DO NOT PRESENT AS CONFIRMED FACT; inspect pinned source before using. |
| Reviewed SHA values are inconsistent | The audit/handoff documents had stale or different heads. | ACCEPT. Always record the exact branch head and workflow run used for each claim. |
| system.py has no grid heat source / heat pump | Current `eso/system.py` calls `heat_pump_production`, `electric_boiler_production`, and `lpg_boiler_production`; tests cover grid-fed HP/boiler and islanded LPG. | PARTLY CORRECTED: the dispatcher has these sources, but the storage optimizer did not accept a system template and therefore could evaluate heat load without the configured plant. |
| simulate_hybrid does not calculate balance residuals | Current code calculates electrical, thermal, battery, sand and water residuals per interval and exposes maximum absolute residuals. | NOT TRUE FOR CURRENT BRANCH. Keep tests and strengthen randomized coverage. |
| 250 EUR/kWh_th unmet-heat penalty distorts search | `CostAssumptions` contains this penalty; optimizer previously constructed a default system with no heat source. | ACCEPT THE UNDERLYING RISK. Optimizer now accepts `system_template`; callers must supply heat sources, grid limits and weather when relevant. Without a source, unmet heat remains explicit and penalized. |

## 2. PV comparison: provenance and correct interpretation

The live benchmark uses archived PVGIS 6 ERA5 TMY (8,760 rows), pvlib 0.16.1 and PySAM 8.0.0, with a 5 kWp fixed plane, 35° tilt, 180° azimuth, DC/AC ratio 1.2 and 14% aggregate losses.

- Variant A — Hay-Davies + SAPM close-mount: pvlib 5,533.81 kWh vs SAM 5,844.03 kWh; -5.3083%; hourly AC RMSE 92.82 W.
- Variant B — Perez + SAM-NOCT: pvlib 5,960.54 kWh vs SAM 5,844.03 kWh; +1.9937%; hourly AC RMSE 27.92 W; maximum hourly difference 235.55 W.
- Variant B peak AC: pvlib 4,166.67 W vs SAM 4,146.19 W.

The approximate 2% value is specifically Variant B's annual cross-engine residual. It is not a measured yield error, and it does not prove either engine is correct. The 5.31% Variant A result shows that model-family choices materially affect the comparison. The remaining discrepancy needs decomposition and independent analytical/measured validation.

Source files:
- `integrations/sam/PVLIB_SAM_COMPARISON_RESULTS.md`
- `integrations/sam/PVLIB_SAM_COMPARISON_RESULTS.json`
- `integrations/sam/compare_pvlib_sam.py`
- `docs/PVGIS_TMY_BENCHMARK.md`

## 3. Current core behavior confirmed from source

Current `eso/system.py`:
- Heat-pump COP is interpolated from outdoor-temperature points.
- The heat pump and electric boiler draw electricity through the shared renewable/battery/grid allocator.
- LPG boiler can supply heat independently of the electric grid.
- Electrical and thermal bus residuals and battery/sand/water storage residuals are calculated per interval and summarized.
- `optimize_storage_sizes` previously created a default `HybridSystemSpec` without carrying a configured heat source, grid limits or weather profile. It could therefore penalize unmet heat even when the intended project had a heat pump or boiler.

The optimizer now accepts:
- `system_template` to preserve heat sources, grid settings, efficiencies, dispatch order and storage power limits while substituting candidate storage capacities;
- `outdoor_temperature_c`, `grid_available` and `timestep_hours`;
- grid import/export and maximum electrical/thermal residuals in each candidate result.

New tests cover a grid-fed heat pump and the no-thermal-source case. A deterministic randomized test runs 1,000 scenarios with heat pump, resistance boiler, LPG, battery, water and sand stores, grid caps and outages, checking electrical, thermal and storage residuals against 1e-9 kWh. CI passed on commit `1fcbae059d73c5a42bfa276fa03809192865b17e` (run 47525861408).

## 4. Engine decisions after review

| Engine | Decision |
|---|---|
| pvlib | ADOPT as main PV calculation library, with independent validation still required. |
| NLR-PySAM / SAM | REFERENCE_ONLY. |
| BREOS | REFERENCE_ONLY. |
| EnergyPlus | REFERENCE_ONLY; golden/reference data only. |
| Modelica Buildings | REFERENCE_ONLY until a clean-Windows FMU POC and runtime redistribution review pass. |
| Modelica Sand | REFERENCE_ONLY; defer physical compatibility assessment. |
| OpenTerrace | BLOCKED; conflicting GPL-3.0 source licence and MIT package metadata. No copying, vendoring or bundling. |

All licences must be checked across source files, bundled assets and transitive dependencies before redistribution.

## 5. Revised execution sequence

1. Close optimizer/system invariant gaps and prove energy-balance behavior.
2. Run a clean Windows x64 packaging spike before adding more external engines.
3. Complete PV benchmark decomposition and independent analytical checks.
4. Complete independent battery tests using manufacturer data and multiple C-rates/SOC windows/temperatures.
5. Build ESO's own multi-node stratified water tank, then compare against analytical cases and EnergyPlus reference cases.

The Windows packaging spike has also been started: a pinned PySide6 6.12.1 / PyInstaller 6.22.3 one-folder workflow is in `.github/workflows/windows-packaging-spike.yml`. Its first Windows result is pending. See `docs/WINDOWS_PACKAGING_SPIKE.md`. PySide6's LGPL/GPL/commercial licensing choices are a separate distribution gate; the POC is not permission to ship a Qt binary.

Defer Modelica FMU, Modelica Sand and OpenTerrace until the own water model is validated. The project-document import workflow is a design-only backlog item and must not be implemented during this validation sequence.

## 6. Project-document import concept (design-only)

Future concept: users may upload PDF, IFC/BIM, CAD drawings (where parsing and licensing permit), spreadsheets, PENB/energy documents, equipment schedules, bills and measured load data. The program would extract candidate geometry and technical values, preserve source references, mark each value as user-supplied / extracted / estimated, expose confidence and uncertainty, and require user review before building a digital building model. Missing dimensions must never be silently invented. The result is a conceptual energy-system proposal, not certified construction documentation. No implementation is authorized in the current phase.
