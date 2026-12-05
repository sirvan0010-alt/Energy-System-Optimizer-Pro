# Engine integration audit — 2026-12-05

## Purpose and decision rule

This is a preliminary source-level integration audit, not a validation report. No third-party engine is selected for production until a reproducible reference case has been run and its outputs compared with an independent reference or measured data.

The product remains a free, vendor-neutral Windows application. The core must remain usable without optional heavy simulation engines. Hydrogen and hydrogen-related storage/control concepts are explicitly out of scope.

## Current repository verification

For branch `feat/multi-technology-storage-core`, commit `613af46d7eb76c5c973ca23584c25391047e51d9`:

- Main CI: PASS (tests and Ruff lint).
- Optional PySAM Windows workflow: PASS.
  - Windows Server 2025 x64, CPython 3.11.9 x64.
  - PySAM 8.0.0 installed.
  - SSC battery smoke test passed.
  - PVWatts V8 smoke test passed.
  - SAM-versus-ESO battery diagnostic completed.
- These results establish execution and test status only; they do not establish independent physical validation or readiness of a packaged Windows desktop application.

## Preliminary engine assessment

| Engine / library | Relevant role | Licence evidence | Integration assessment | Current decision |
|---|---|---|---|---|
| NLR-PySAM / SSC | PV, battery and other SAM performance models | PySAM and SSC identify BSD-3-Clause; SAM states redistribution and derivative software are permitted under BSD-3-Clause terms | Python wrapper around native SSC; Windows x64 wheels exist. The tested optional dependency runs on Windows Server 2025 with Python 3.11.9. Pin exact versions and retain notices for all bundled dependencies. | **Proceed with optional adapter POC.** |
| BREOS | PV + battery simulation, degradation and economics | Release v0.8.1 (2026-11-26); BSD-3-Clause in release metadata and checked-in LICENSE; Python >=3.11.5 | Python-first and potentially convenient for comparison/optimization. Core dependencies include NumPy, pandas, pvlib, SciPy and threadpoolctl; optional extras add optimization, weather and plots. Supports both DC-coupled (default) and AC-coupled batteries with a separately modelled battery inverter; native degradation path is calibrated for LFP. | **Run an AC-coupled and a DC-coupled comparison POC.** |
| EnergyPlus | Building loads, HVAC and stratified hot/chilled-water tanks | Project describes a permissive BSD-style / BSD-3-like licence | Mature whole-building engine, not a lightweight tank-only library. Stratified tank model includes multiple nodes, vertical conduction, inter-node flow and inversion mixing. Best as a reference engine or optional building-level adapter; assess process/runtime and input-model complexity. | **Run a minimal tank reference case.** |
| Modelica Buildings Library | Dynamic HVAC, water/ice tanks, PCM, borefields and electrical storage | Official project site identifies 3-Clause BSD; current release reported as 14.0.0 (2026-10-05) | Broad, well-maintained physical component library. Requires a Modelica toolchain/solver and an export/runtime strategy (e.g. FMU) for Windows distribution. Need identify exact stratified tank component and confirm supported OpenModelica version. | **Strong candidate for detailed thermal models; prototype FMU route.** |
| Modelica Sand Heating Package | Silica-sand thermal storage | Repository LICENSE is BSD 3-Clause | Domain-specific package, but README references Modelica Buildings Library 9.0.0. Compatibility with current Buildings 14.0.0 and present OpenModelica releases is not established. Repository is small and activity evidence is limited. | **Keep as a research/reference candidate; test compatibility before adoption.** |
| OpenTerrace | Packed-bed thermal storage | **Conflicting upstream evidence:** `LICENSE.txt` contains GPL-3.0, while `pyproject.toml` declares MIT; PyPI metadata also reports MIT. | Pure-Python framework using NumPy, SciPy and Numba. The rights-holder's intended licence for the actual source is unresolved. A package metadata field cannot safely override a contradictory checked-in licence file. | **Blocked for bundling/integration pending written maintainer clarification and repository correction. External use as a benchmark also requires respecting the licence of the copy used.** |

## Technical observations and risks

### BREOS

- The latest GitHub release checked is v0.8.1, published 2026-11-26. Its release notes explicitly warn that several earlier results may change because of bug fixes in battery thermal behavior, offset-stamped load profiles, leap-year weather handling and other edge cases.
- The release's `pyproject.toml` declares BSD-3-Clause and Python >=3.11.5. The stable release is the correct initial pin for a reproducible test; do not build against moving `develop`.
- Core dependencies are NumPy >=2.0, pandas >=2.3.3, pvlib >=0.14,<0.16, SciPy >=1.14 and threadpoolctl >=3.5.0. Optional extras include Numba, matplotlib, pymoo and weather utilities. This is substantially heavier than the ESO core and requires a separate dependency/packaging evaluation.
- The project uses pvlib for PV modelling and can load custom weather and load profiles. Its README says the location quick-start fetches TMY weather from PVGIS; defaults and external data access must be disabled/replaced for offline, reproducible benchmarks.
- BREOS v0.8.1 release notes include fixes to battery temperature scaling and timestamp/load-profile alignment. This is a reminder to pin the exact version and preserve provenance; do not assume earlier BREOS outputs are interchangeable.
- The current configuration reference uses `battery_coupling = "ac"` to select an AC-coupled battery inverter; DC coupling remains the default. The v0.8.1 source includes dedicated tests for AC coupling, AC dispatch and AC-coupled optimization. Its native battery degradation model is field-calibrated for LFP; BLAST options have their own chemistry-specific model definitions.
- Therefore BREOS is a credible comparison candidate for both PV + DC-coupled and PV + AC-coupled battery scenarios, but not a universal model for every chemistry or battery ageing mechanism.

### OpenTerrace licence discrepancy

- The upstream `main/LICENSE.txt` contains the GNU GPL version 3 text.
- The same upstream branch's `pyproject.toml` declares `license = "MIT"`; PyPI metadata also reports MIT.
- This is a material conflict. Do not treat either a package metadata field or a checked-in licence file as conclusively resolving the rights-holder's intent. Obtain written maintainer clarification for a pinned commit/release and ask that the repository be corrected before any distribution or integration decision.
- Until then, OpenTerrace is blocked from bundling/integration. Process separation is not a guaranteed legal workaround. Even external benchmarking must preserve the licence obligations applicable to the copy used.

### SAM / PySAM

- PySAM 8.0.0 maps to SAM 2026.7.3 / SSC 308.
- The corrected residential battery test uses `batt_dispatch_choice=2` (InputBatteryPower), for which `batt_custom_dispatch` is the documented schedule input.
- The previous use of choice 3 with `batt_custom_dispatch` was invalid for the intended comparison and is superseded.
- The current battery SOC comparison is calibrated using SAM's own reported average round-trip efficiency. It is a diagnostic of SOC accounting, not independent validation of battery efficiency.
- PVWatts smoke test uses synthetic weather. Its annual kWh output must not be used for site design or economics.
- Production benchmark must use a pinned, provenance-recorded TMY/EPW or measured weather series and identical inputs in both engines.

### BREOS

- The configuration documentation describes `battery_rte` as round-trip efficiency split evenly between charge and discharge.
- Release v0.8.1 requires Python >=3.11.5, while ESO currently declares Python >=3.10. Do not silently raise ESO's minimum version; first test a dedicated optional environment or isolated worker.
- BREOS v0.8.1 supports both DC and AC coupling. DC is the default; `battery_coupling = "ac"` gives the battery its own inverter on the AC bus, with explicit inverter rating/efficiency inputs. Upstream tests cover AC coupling, AC dispatch and AC-coupled optimization. This corrects an older documentation/search result that incorrectly suggested AC coupling was unsupported.
- Native battery degradation calibration is described as LFP-specific. Other chemistries must not be represented as equally validated by selecting a generic battery label.
- A comparison must distinguish energy dispatch, battery state accounting, degradation, PV conversion and economics rather than treating one aggregate score as proof of model equivalence.

### Water thermal storage

- EnergyPlus provides a stratified tank model with multiple equal-volume nodes and inter-node transport/mixing effects. This is materially more detailed than the project's current single-node tank model.
- Modelica Buildings Library offers reusable dynamic thermal storage and HVAC components. It may be a better component-level physics library, but introduces a Modelica compiler/solver or FMU deployment dependency.
- Keep water storage strictly thermal (kWh_th / kW_th). Do not report it as electrical storage unless a separately modelled heat-to-power conversion path is added.

### Sand thermal storage

- Modelica Sand is permissively licensed, but its stated dependency on Buildings Library 9.0.0 must be checked against the selected current toolchain.
- OpenTerrace has a material licence conflict: the checked-in `LICENSE.txt` is GPL-3.0, while `pyproject.toml` declares MIT and PyPI metadata reports MIT. Do not assume either statement resolves the conflict. Keep it blocked from bundling/integration until the maintainers clarify the authoritative licence for a pinned commit/release in writing and correct the repository. Process isolation is not a guaranteed legal workaround.
- A valid comparison needs geometry, material properties, inlet/outlet boundary conditions, mass flow, heat transfer correlations, insulation and initial temperature to be aligned. Comparing only stored kWh_th is insufficient.

## Recommended next work

1. Build a pinned real-weather PV benchmark: one location, one TMY/EPW source, exact timezone and units, fixed module/inverter/tilt/azimuth/loss assumptions, and hourly SAM-versus-ESO output comparison.
2. Expand battery cases using independently specified efficiency/product data. Cover at least two SOC windows, multiple C-rates and more than one temperature; compare per-step energy balance and throughput as well as SOC.
3. Initial BREOS 0.8.1 Windows API smoke test has passed for PV calculation and both DC-/AC-coupled battery execution. Results and limitations are recorded in `docs/BREOS_POC_RESULTS_2026-12-05.md`. Next, build an identical-weather/load comparison against SAM; do not treat the synthetic smoke run as accuracy validation.
4. Build a minimal EnergyPlus stratified hot-water tank reference case. Compare it with the existing ESO one-node model under identical boundary conditions.
5. Prototype one Modelica Buildings tank exported as an FMU; record solver, FMU standard, binary dependencies, runtime, and Windows packaging impact.
6. Test Modelica Sand against its declared Buildings 9.0.0 dependency and a current toolchain before deciding whether it can be maintained.
7. Keep OpenTerrace as an external benchmark unless a formal licence review approves the intended distribution architecture.
8. Only after these tests define the common adapter API. Do not design it around unverified assumptions from one engine.

## Acceptance criteria before production selection

- Reproducible, pinned engine and dependency versions.
- Documented licence and redistribution obligations for every shipped binary/package.
- Identical, unit-checked inputs and explicit timezone/time-step semantics.
- Energy-balance residuals and numerical tolerances recorded.
- Comparison against independent data/reference results, not merely cross-calibration.
- Performance measured on a representative Windows machine.
- Optional engine failure or absence must not break the lightweight core.
- Clear model-fidelity labels and limitations in user-facing results.

## Primary sources checked

- PySAM 8.0.0 release notes: https://nrel-pysam.readthedocs.io/en/main/version_changes/8.0.0.html
- PySAM Battery module reference: https://nrel-pysam.readthedocs.io/en/latest/modules/Battery.html
- SAM open-source and redistribution terms: https://sam.nlr.gov/sam-open-source.html
- SSC repository and licence: https://github.com/NatLabRockies/ssc
- BREOS v0.8.1 release: https://github.com/Str4vinci/breos/releases/tag/v0.8.1
- BREOS v0.8.1 project metadata: https://github.com/Str4vinci/breos/blob/v0.8.1/pyproject.toml
- BREOS package metadata: https://pypi.org/project/breos/
- BREOS configuration reference: https://breos.readthedocs.io/en/latest/getting-started/configuration.html
- EnergyPlus repository and licence summary: https://github.com/NatLabRockies/EnergyPlus
- EnergyPlus current documentation: https://energyplus.readthedocs.io/en/latest/
- Modelica Buildings Library release and licence: https://simulationresearch.lbl.gov/modelica/
- Modelica Sand repository: https://github.com/sbslab/modelica-sand
- OpenTerrace repository: https://github.com/OpenTerrace/openterrace-python
- OpenTerrace package metadata: https://pypi.org/project/openterrace/

This document records a preliminary engineering assessment. OpenTerrace's upstream licence declarations are inconsistent (GPL-3.0 text in LICENSE.txt versus MIT in pyproject.toml/PyPI metadata); this is a blocking unresolved issue, not a licence determination. Licence compatibility for a specific bundled application and any derivative-work question must be reviewed against the actual distribution architecture and complete dependency notices before release.
