# Technical Integration Plan

**Status:** Approved direction; audit in progress  
**Created:** 2026-12-05  
**Target branch:** `feat/multi-technology-storage-core`  
**Related project context:** [AI_HANDOFF.md](AI_HANDOFF.md), [ARCHITECTURE.md](ARCHITECTURE.md), [STORAGE_MODELS.md](STORAGE_MODELS.md)

## 1. Decision and scope

The project will not independently reimplement every specialist physics model before evaluating mature open-source engines. The order is:

1. Audit SAM and BREOS for photovoltaic generation and batteries.
2. Audit EnergyPlus and Modelica Buildings Library for hot-water thermal storage.
3. Audit Modelica Sand and OpenTerrace for sand/packed-bed thermal storage.
4. Benchmark current ESO models against the selected reference engines on identical, explicitly documented inputs.
5. Select components and normalize their inputs, outputs, units, time bases, state handling and diagnostics behind ESO-owned adapters.
6. Build ESO's own system-level optimizer, scenario comparison and user interface above those adapters.

**No external engine is approved for production integration yet.** The current ESO models remain the baseline and fallback until the audit, license review, benchmark and packaging proof-of-concept have passed.

Hydrogen remains explicitly out of project scope.

## 2. Current repository constraints discovered

The repository currently declares:
- project license: MIT (`LICENSE`, `pyproject.toml`);
- Python requirement: `>=3.10`;
- core runtime dependency: Streamlit only;
- current battery, sand and water models are ESO-owned screening models.

This matters for integration:
- BSD-3-Clause components are generally compatible with an MIT-licensed project when notices and license conditions are preserved; still inspect every dependency and bundled asset.
- A GPL component must not be copied into or linked into a distributed combined application without a deliberate licensing decision. Process isolation does not automatically settle every derivative-work question; obtain a legal review where needed.
- BREOS currently requires Python `>=3.11.5`, whereas ESO declares `>=3.10`. Do not silently raise the whole project's minimum Python version. First test an optional adapter environment or isolated worker and measure packaging complexity.
- Heavy scientific runtimes should not become mandatory dependencies of the lightweight core before a working proof-of-concept.

## 3. Candidate audit matrix

| Domain | Candidate | Initial evidence | First technical question | Initial status |
|---|---|---|---|---|
| PV | NREL SAM / SSC / PySAM | BSD-3-Clause; detailed PV, PVWatts and hybrid/battery models; Python wrapper around SSC | Which model and API give reproducible hourly AC output and can run in a packaged Windows app? | High-priority candidate |
| PV + battery | BREOS | BSD-3-Clause; Python library; pvlib-based PV pipeline, hourly energy balance, battery ageing, economics and optional NSGA-II | Can its PV/battery model be used independently of its assumptions, weather fetch and economic layer? | High-priority candidate |
| Water tank | EnergyPlus | BSD-like license; stratified hot-water tank with multiple nodes, conduction, inter-node flow and inversion mixing | Can we invoke the model reliably as a headless engine and extract per-node state and heat flows? | High-priority candidate |
| Water tank | Modelica Buildings Library | 3-Clause BSD; stratified and enhanced stratified tanks, validation models and examples | Can a small tank model be exported as an FMU and run reproducibly on Windows? | High-priority candidate |
| Sand | Modelica Sand Heating Package | BSD-3-Clause; silica-sand TES models, subsystems and controls; depends on Buildings Library 9.0.0 according to its README | Does the package represent the desired geometry, heat transfer and operating temperatures, and can it be maintained with a current Buildings Library? | High-priority candidate |
| Sand | OpenTerrace | FVM packed-bed thermal storage framework; upstream licensing metadata conflict discovered | Which license is actually authorized for the exact release/source revision, and can the model represent our sand vessel and heat-transfer circuit? | **Blocked pending license clarification** |

### 3.1 Preliminary findings and primary references

**SAM**
- SAM's source is licensed BSD-3-Clause and NLR says modified versions may be redistributed subject to the license.
- PySAM is a Python wrapper around the SAM Simulation Core (SSC) API.
- SAM has detailed PV-battery and simplified PVWatts-battery models; its battery model includes lithium-ion, lead-acid and flow batteries, dispatch options, and detailed voltage, temperature and degradation modelling.
- The battery documentation describes both behind-the-meter and front-of-meter configurations. Some automatic sizing/dispatch workflows use a remote REopt API; the ESO core must not depend on remote services for local/offline operation.
- Sources: https://sam.nlr.gov/sam-open-source.html ; https://sam.nlr.gov/battery-storage/ ; https://samrepo.nlr.gov/help/technology_options.html ; https://nrel-pysam.readthedocs.io/en/latest/

**BREOS**
- Current upstream `develop` metadata inspected during this audit declares version 0.8.1, BSD-3-Clause and Python `>=3.11.5`. Recheck the stable release tag before pinning.
- BREOS describes an hourly pipeline for rooftop PV, battery, ageing, economics and emissions. It uses pvlib for PV physics, BLAST-Lite-derived battery-life models, and optional pymoo NSGA-II optimization.
- BREOS explicitly notes that its own model choices, defaults and composition errors are its responsibility, not pvlib's.
- Treat BREOS as a candidate reference engine, not as ground truth. Its bundled H0 load profiles, weather defaults, economics and PV assumptions must be disabled or replaced for fair comparisons.
- Sources: https://github.com/Str4vinci/breos ; https://breos.readthedocs.io/en/latest/ ; https://pypi.org/project/breos/

**EnergyPlus**
- EnergyPlus stratified hot-water tanks divide the tank into multiple equal-volume nodes. Nodes interact through vertical conduction, inter-node fluid flow and temperature-inversion mixing; the model solves node energy balances with substeps.
- This is a more suitable physical reference than ESO's current one-node tank for stratification and outlet-temperature comparisons.
- Sources: https://energyplus.readthedocs.io/en/latest/guides/input-output-reference/1.24-group-water-heaters.html ; https://energyplus.net/

**Modelica Buildings Library**
- Current official documentation reports version 14.0.0, 3-Clause BSD and more than 3,000 tested models/functions.
- Storage package includes `Stratified`, `StratifiedEnhanced`, `StratifiedEnhancedInternalHex`, ice storage, examples and validation models.
- Enhanced stratification requires at least four fluid segments.
- Sources: https://simulationresearch.lbl.gov/modelica/ ; https://build.openmodelica.org/Documentation/Buildings.Fluid.Storage.html ; https://build.openmodelica.org/Documentation/Buildings.Fluid.Storage.StratifiedEnhanced.html

**Modelica Sand**
- Upstream repository contains a BSD-3-Clause license and a Modelica package for silica-sand thermal energy storage in building and district heating systems.
- Its README references Modelica Buildings Library 9.0.0. Compatibility with current Buildings Library v14.0.0 must be checked rather than assumed.
- Sources: https://github.com/sbslab/modelica-sand ; https://github.com/sbslab/modelica-sand/blob/master/LICENSE

**OpenTerrace — license discrepancy**
- GitHub `main/LICENSE.txt` contains the GNU GPL version 3 license text.
- The same branch's `pyproject.toml` declares `license = "MIT"`; PyPI metadata also reports MIT.
- These statements conflict. Neither package metadata nor a repository badge alone resolves the rights-holder's intended license. Do not vendor, bundle, link into the distributed application, or ship OpenTerrace until maintainers clarify the authoritative license for a pinned commit/release in writing and the repository is corrected.
- Even if MIT is confirmed, audit its dependencies and attribution. If GPL-3.0 is confirmed, evaluate whether a separately installed/user-managed executable is legally and operationally acceptable; do not assume process separation is a legal workaround.
- Sources: https://github.com/OpenTerrace/openterrace-python ; https://raw.githubusercontent.com/OpenTerrace/openterrace-python/main/LICENSE.txt ; https://raw.githubusercontent.com/OpenTerrace/openterrace-python/main/pyproject.toml ; https://pypi.org/project/openterrace/

## 4. Audit procedure — same inputs, no hidden defaults

Every candidate is evaluated using version-pinned software, a frozen input file, a fixed timestep and explicit units. Record:
- repository URL, release/tag and immutable commit SHA;
- runtime and operating-system version;
- license files and all direct/transitive runtime dependencies;
- complete input file and any generated weather/load data;
- model configuration and all default values that remain active;
- output variables, units, missing values and numerical solver settings;
- wall-clock runtime, peak memory and failure behavior;
- exact commands and scripts required to reproduce the run.

Never compare results if one engine silently fetches weather, applies a different load profile, uses a different timestep, or has a different inverter/battery boundary.

### 4.1 Benchmark PV and battery

Run the following staged cases:

**PV-A — controlled PV physics**
- Fixed site latitude/longitude and timezone.
- Same timestamped plane-of-array irradiance, ambient temperature and wind series.
- Same module nameplate, temperature coefficients, tilt, azimuth, DC wiring losses, soiling/shading assumptions and inverter efficiency/limits.
- Compare DC power, AC power, clipping, temperature and integrated AC energy.
- First use a deterministic short profile; then a full 8,760-hour weather year.

**PV-B — multi-plane roof**
- At least two arrays with different azimuth/tilt.
- Same irradiance series per plane and same module/inverter assumptions.
- Compare per-array and total production.

**BAT-A — battery energy balance**
- Disable PV and use a prescribed AC-side charge/discharge schedule.
- Match nominal/usable energy, charge/discharge power, SOC bounds, initial SOC, charge/discharge efficiencies and timestep.
- Compare SOC trajectory, AC charge/discharge energy, losses and unmet energy.
- Explicitly map AC-coupled vs DC-coupled topology; do not compare unlike boundaries.

**BAT-B — PV self-consumption**
- Reuse the exact PV and load time series.
- Compare self-consumption, grid import/export, curtailment, battery throughput and SOC.
- First use a prescribed dispatch schedule; only afterwards compare native dispatch strategies.

**BAT-C — ageing**
- Same temperature, C-rate, depth-of-discharge distribution, SOC dwell, calendar duration and throughput.
- Compare capacity fade and replacement threshold only where models expose equivalent definitions.
- Do not compare a cycle-count heuristic with a voltage/temperature electrochemical model as if they were the same model.

### 4.2 Benchmark hot-water tank

**WATER-A — no-flow thermal loss**
- Same geometry, volume, water properties, insulation, ambient temperature and initial uniform temperature.
- No charge/discharge flow.
- Compare stored energy and heat loss over time.

**WATER-B — stratification**
- Same tank geometry and node count where possible; use at least four nodes for the enhanced Modelica model.
- Same initial temperature profile.
- Same source-side and use-side mass-flow schedules, inlet temperatures and port heights.
- Compare temperature at every node, top/bottom outlet temperature, useful delivered heat, return temperature and energy closure.

**WATER-C — inversion and mixing**
- Prescribe a temperature inversion event and compare mixing/redistribution behavior.
- Record whether each model mixes instantaneously, numerically or with a calibrated mixing coefficient.

**WATER-D — heat exchanger**
- Same primary/secondary flow, inlet temperatures, heat-exchanger UA or equivalent effectiveness data.
- Do not equate ideal heater power with useful heat delivered to the load.

The current ESO one-node model cannot reproduce stratification. The expected difference is a model-scope difference, not automatically a software defect. Keep its one-node analytical result as a limiting/reference case and compare multi-node outputs only after defining a consistent aggregated output (total stored energy and outlet temperatures).

### 4.3 Benchmark sand / packed bed

**SAND-A — static heat capacity**
- Same sand mass, bulk density, specific heat, temperature interval and reference temperature.
- Compare ideal stored sensible heat using an independent analytical calculation.

**SAND-B — lumped standing loss**
- Use a geometry and boundary condition that can be reduced to the same lumped (U A Delta T) model.
- Compare the current ESO first-order standing-loss estimate against the reference model under the same mean temperature and ambient conditions.

**SAND-C — transient packed bed**
- Same vessel dimensions, void fraction, sand properties, heat-transfer medium properties, flow rate, inlet temperature profile, wall insulation and initial temperature field.
- Compare spatial/axial temperature profiles, outlet temperature, stored energy, delivered heat, pressure drop if available, and total energy closure.
- ESO's current lumped model is not expected to match spatial temperature gradients. This case determines whether a specialist engine should replace it.

### 4.4 Metrics and acceptance

Report at minimum:
- MAE, RMSE and maximum absolute error for comparable time-series variables;
- relative error for integrated energy (only when the reference denominator is not near zero);
- energy-balance residual per step and over the full run;
- peak and average output differences;
- runtime and peak memory;
- robustness under boundary and invalid-input cases.

Do not choose a universal accuracy threshold before the benchmark definition is frozen. For each case, write a pre-run acceptance criterion based on physical scope, solver tolerance and measurement uncertainty. The minimum invariant is that energy balance residuals must be explainable and bounded by the documented numerical tolerances. All thresholds and failed tests must be reported, not tuned after seeing the results.

## 5. ESO-owned normalized adapter contract

The optimizer and UI must never import SAM, BREOS, EnergyPlus, Modelica or OpenTerrace directly. They call ESO-owned adapters.

Suggested conceptual interface:

```python
class SimulationAdapter(Protocol):
    engine_id: str
    engine_version: str

    def capabilities(self) -> ModelCapabilities: ...
    def validate(self, request: SimulationRequest) -> ValidationReport: ...
    def simulate(self, request: SimulationRequest) -> SimulationResult: ...
```

The concrete types are to be designed in a separate implementation PR after the audit, not prematurely frozen in this planning document.

### 5.1 Common request fields

- `schema_version`;
- `scenario_id`;
- `timestamps` (timezone-aware chronology, canonical internal time base UTC);
- `timestep_seconds`;
- `initial_state`;
- `boundary_conditions`;
- `parameters` with explicit units;
- `control_schedule`;
- `data_provenance` and uncertainty/confidence metadata;
- `requested_outputs`.

### 5.2 Common result fields

- engine name, version, commit and model identifier;
- timestamps and timestep;
- state trajectories;
- per-step electrical energy/power (kWh_e/kW_e);
- per-step useful thermal energy/power (kWh_th/kW_th);
- heat losses and conversion losses separately;
- SOC or thermal state;
- grid import/export, curtailment and unmet load where applicable;
- energy-balance residuals;
- warnings, assumptions, unsupported features and solver diagnostics;
- runtime and reproducibility metadata.

Do not merge electrical and thermal energy into an untyped generic `energy` field. Do not assume that a thermal store can return electricity. Keep SI quantities internally where appropriate and convert to display units at the boundary.

### 5.3 Time and state rules

- Every series must have the same explicit timestamps or a documented resampling policy.
- Define whether each value is instantaneous, interval-average power or interval energy.
- Define whether a timestep's energy is attributed to the start or end of the interval.
- Define initial/final state and cyclic-boundary assumptions explicitly.
- Reject duplicate timestamps, gaps not covered by policy, NaN/Inf, negative physical quantities where invalid, and inconsistent series lengths.
- Never hide resampling or interpolation; record it in result metadata.

## 6. Integration and distribution strategy

Prefer a modular monolith with engine adapters. Use an out-of-process worker for an engine when its native dependencies, runtime, license or Python version would contaminate the core application. A worker may use JSON/CSV/Parquet or FMU interfaces, but the boundary must be versioned and tested.

Candidate integration paths:
- **SAM:** PySAM/SSC Python API proof-of-concept first; also test Windows wheel/native runtime and offline execution. Do not depend on REopt cloud dispatch for local operation.
- **BREOS:** optional adapter in a Python `>=3.11.5` environment; test if its PV and battery modules can be called independently and whether ESO's supported runtime should move from Python `>=3.10`.
- **EnergyPlus:** headless executable or supported API; compare subprocess execution and extraction of node outputs. Package size and native runtime must be measured.
- **Modelica Buildings / Sand:** create a minimal validated tank/sand model and export an FMU if the toolchain supports the needed Modelica features. Test the chosen FMI runtime and Windows packaging.
- **OpenTerrace:** blocked until licensing conflict is resolved. If cleared, test direct Python adapter and dependency footprint.

The base application must remain usable without optional specialist engines. An engine that is unavailable must produce an explicit capability warning, not silently fall back to a different physical model.

## 7. Selection gates

A candidate may be selected only after passing all applicable gates:

1. **Technical scope:** its model covers the physical phenomena needed by the product use case.
2. **Reproducibility:** pinned version, deterministic input and reproducible output.
3. **Validation:** official validation examples/tests and independent benchmark results are reviewed.
4. **License:** exact source revision and all dependencies are compatible with distribution plans; notices are preserved.
5. **Integration:** adapter proof-of-concept passes on supported Windows environment.
6. **Performance:** runtime and memory fit the intended scenario/optimization loop.
7. **Maintenance:** project activity, release cadence, issue response and dependency health are acceptable.
8. **User transparency:** outputs can expose assumptions, limitations, engine version and diagnostics.

The outcome for each candidate must be one of:
- `ADOPT` — use as the production reference engine behind an adapter;
- `ADAPT` — reuse selected modules or methods after license review;
- `REFERENCE_ONLY` — use for benchmark/validation but not ship;
- `REJECT` — inadequate scope, license, reliability or packaging.

## 8. Work packages

| ID | Work package | Deliverable | Exit condition |
|---|---|---|---|
| TI-01 | Pin and audit SAM/PySAM | License/dependency report, PV and battery capability matrix, Windows POC | Reproducible offline PV and battery run |
| TI-02 | Pin and audit BREOS | Versioned module map, input/output map, dependency and license report | Reproducible run on frozen input; Python runtime decision |
| TI-03 | Audit EnergyPlus water tank | Model mapping, input deck, node output extraction, Windows POC | Reproducible no-flow and stratified-flow runs |
| TI-04 | Audit Modelica water tank | Modelica example, validation review, FMU and runtime POC | Reproducible FMU simulation with node outputs |
| TI-05 | Audit Modelica Sand | Compatibility and model-scope report, reproducible example | Verified current toolchain and comparable transient case |
| TI-06 | Resolve OpenTerrace licensing and audit | Written upstream clarification, pinned source/license, model POC if cleared | License ambiguity resolved before integration |
| TI-07 | Build common benchmark fixtures | Frozen JSON/CSV inputs, scripts, checksums, metric reports | All selected engines consume same boundary data |
| TI-08 | Decide normalized API | Typed request/result schema, units and capability model | Contract review and adapter tests |
| TI-09 | Select engines and architecture | ADR per technology and updated roadmap | Explicit ADOPT/ADAPT/REFERENCE_ONLY/REJECT decision |
| TI-10 | Implement adapters | Isolated adapter packages/workers | Integration tests and Windows smoke test |
| TI-11 | Build system optimizer | Optimization over normalized simulation interface | Deterministic scenarios and explainable Pareto results |
| TI-12 | Build user interface | User-friendly Windows application | Works without Python installation or manual toolchain setup |

## 9. Immediate next actions

1. Pin exact candidate versions and commit SHAs (SAM, BREOS, EnergyPlus, Buildings Library, Modelica Sand and OpenTerrace).
2. Inspect full dependency/license trees and record SPDX identifiers; resolve OpenTerrace license conflict with maintainers.
3. Build the first minimal controlled fixtures:
   - one-day PV/battery dispatch;
   - one-day water tank no-flow and stratified draw;
   - one-day packed-bed heating/cooling cycle.
4. Run the existing ESO models against analytical baselines first, then against specialist engines.
5. Publish benchmark scripts, raw outputs and comparison report in the repository.
6. Only then make an architecture decision and add optional dependencies/adapters.

## 10. Explicit non-goals during this audit

- Do not rewrite the ESO physics models just to imitate a candidate engine.
- Do not add all candidate libraries as mandatory dependencies.
- Do not select an engine based only on stars, claims, a paper abstract or a successful demo.
- Do not silently change the project's MIT license or Python minimum version.
- Do not make the user install a complex Modelica/EnergyPlus development toolchain.
- Do not merge the draft PR or modify `main` without explicit user approval.
- Do not add hydrogen or hydrogen storage.


## 11. Audit baseline snapshot — 2026-12-05

The following upstream branch heads were resolved to immutable commits during the initial audit. These are **audit snapshots**, not yet selected production versions. A branch head may be newer than the latest stable release; compare release tags and changelogs before choosing a shipping dependency.

| Candidate | Ref inspected | Immutable commit SHA | Commit date (UTC) | Snapshot purpose |
|---|---|---|---|---|
| NREL SAM | `develop` | `784177b634fa1475fda6672b70595e087a238aea` | 2026-10-06 | SSC/SAM source and license audit |
| BREOS | `develop` | `721b55d4332616ba9b543691ea2558f13a742a6b` | 2026-12-04 | Current module/dependency/API audit; branch metadata reports 0.8.1 in pyproject at this snapshot |
| EnergyPlus | `develop` | `8accd24bc32638e48ceb56d0f38b3c03a4b11818` | 2026-12-04 | Stratified water-tank source/docs audit |
| Modelica Buildings | `master` | `78ae06419462eeed5f882db4e10bd1e6345ba034` | 2026-12-03 | Current stratified storage models and FMU feasibility |
| Modelica Sand | `master` | `7f6dc040106c6a21471c8f1d756ada0d49d9a3ec` | 2023-10-02 | Sand package source and Buildings 9.0 compatibility investigation |
| OpenTerrace | `main` | `236ea5dde7e30db85367849f92645760823485b3` | 2025-09-22 | License discrepancy and packed-bed model audit; integration blocked |

Immutable source links:
- SAM: https://github.com/NatLabRockies/SAM/tree/784177b634fa1475fda6672b70595e087a238aea
- BREOS: https://github.com/Str4vinci/breos/tree/721b55d4332616ba9b543691ea2558f13a742a6b
- EnergyPlus: https://github.com/NatLabRockies/EnergyPlus/tree/8accd24bc32638e48ceb56d0f38b3c03a4b11818
- Modelica Buildings: https://github.com/lbl-srg/modelica-buildings/tree/78ae06419462eeed5f882db4e10bd1e6345ba034
- Modelica Sand: https://github.com/sbslab/modelica-sand/tree/7f6dc040106c6a21471c8f1d756ada0d49d9a3ec
- OpenTerrace: https://github.com/OpenTerrace/openterrace-python/tree/236ea5dde7e30db85367849f92645760823485b3

### Additional compatibility findings

- ESO currently declares Python >=3.10.
- BREOS development snapshot declares Python >=3.11.5 and uses NumPy >=2.0, pandas >=2.3.3, pvlib >=0.14,<0.16 and SciPy >=1.14. A separate optional worker is the safer initial POC than changing ESO's core runtime.
- OpenTerrace's exact pinned source has GPL-3.0 text in `LICENSE.txt`, while the same source's `pyproject.toml` declares MIT. This remains a hard stop until upstream resolves it.
- Modelica Sand README references Buildings Library 9.0.0, while the current Buildings documentation snapshot is 14.0.0. First reproduce the Sand package with its declared 9.0.0 dependency, then separately test a port to current Buildings. Do not mix the two experiments.
- EnergyPlus's license includes a software naming/attribution condition in addition to the BSD-like redistribution conditions. Preserve its license and review exact distribution requirements.

### Audit status after baseline pinning

Completed:
- initial upstream source/license metadata inspection;
- immutable source commit capture;
- current ESO license/runtime constraints recorded;
- candidate-specific technical benchmark plan defined.

Not completed:
- clean environment installs/builds;
- dependency SBOM and full transitive license audit;
- reference simulations;
- numerical comparison against ESO;
- Windows packaging proof-of-concept;
- any production engine selection.

No model is approved for integration yet.


## 12. Deeper source inspection — model scope and integration risks

This section records findings from reading source files at the immutable snapshots in Section 11. It is still a static source audit; none of these projects has been installed or executed in the ESO environment.

### 12.1 BREOS — more than a PVWatts wrapper, but its facade is opinionated

At the pinned development snapshot:
- Public package exports `App`, PV production functions, `BatteryConfig`, `simulate_energy_balance`, battery degradation registry, economics, optimization and weather helpers.
- The documented `App` facade expects location, PV module count/arrays and annual consumption; it can fetch or load weather and constructs a complete PV/load/battery/economics pipeline.
- The current facade and configuration layer is broad and feature-rich. It is not yet established that the exact PV and battery submodels can be called cleanly with arbitrary ESO-owned time series without invoking BREOS's load/weather assumptions.
- The package is actively changing on `develop`; pin a release/commit and do not depend on unpinned development APIs.
- The development `pyproject.toml` includes NumPy >=2.0, pandas >=2.3.3, pvlib >=0.14,<0.16 and SciPy >=1.14; optional extras include Numba, pymoo, Open-Meteo and plotting. This dependency set is materially heavier/newer than ESO's current core.
- Next code audit: inspect `breos.solar`, `breos.battery`, `breos.weather`, public dataclasses and tests for energy conservation. Build a minimal call that passes a fixed in-memory weather/load series and does not make network calls.

**Preliminary integration hypothesis:** BREOS may be the fastest Python-native route for PV/battery benchmarking, but the first proof must establish that it accepts externally supplied weather and demand profiles without hidden profile scaling, location fetches or economics. Do not select it as the optimizer; ESO owns system-level optimization.

Source snapshot: https://github.com/Str4vinci/breos/tree/721b55d4332616ba9b543691ea2558f13a742a6b

### 12.2 SAM — powerful battery model, but watch the simulation boundary

The official SAM docs distinguish Detailed PV-Battery, simplified PVWatts-Battery, Custom Generation Profile-Battery and Standalone Battery. Battery dispatch can be automatic or supplied as a manual time-series schedule. The detailed battery model covers voltage, temperature and degradation; supported chemistries include lithium-ion, lead-acid and flow batteries.

Important for a fair comparison:
- choose one explicit topology (AC-coupled or DC-coupled);
- match whether PV generation is measured at DC array output, inverter output or AC bus;
- distinguish battery DC energy from AC-side charge/discharge energy;
- do not use SAM's REopt API workflow in an offline test;
- choose the appropriate SAM model for the case rather than compare a simplified PVWatts battery against a detailed SSC model and interpret the difference as an error.

**Preliminary integration hypothesis:** SAM/PySAM is a strong independent reference for detailed PV/battery behavior and may be a useful optional high-fidelity engine. Its Windows native library, package size, license notices and execution time inside optimizer loops still require POC.

Sources: https://sam.nlr.gov/battery-storage/ ; https://samrepo.nlr.gov/help/technology_options.html ; https://nrel-pysam.readthedocs.io/en/latest/

### 12.3 Modelica Sand — not a generic low-temperature sand tank

Source inspection shows that the package is a system-level particle-storage plant, not just a generic sand heat-capacity block:
- It includes particle heater control, particle conveyor, sand loop, heat exchangers and plant examples.
- Its plant example uses a `Buildings.Fluid.Storage.StratifiedEnhancedInternalHex` tank with a sand medium and an internal heat exchanger.
- The example's nominal sand temperature is around 1,200 °C and the package uses high-temperature air/water interfaces and a particle conveyor.
- Its README declares Buildings Library 9.0.0 as a dependency.

Implications:
- This package may be a valuable reference for high-temperature industrial particle storage and controls.
- It is not automatically suitable for a domestic low-temperature sand store or for an ESO model where the sand is a stationary packed bed heated by an embedded pipe.
- First reproduce the published/example plant with Buildings 9.0.0. Separately assess whether its storage vessel and media model can be adapted to a stationary sand tank at the user's intended temperature range.
- Compatibility with Buildings v14 is a separate migration task, not a default assumption.

Source snapshot: https://github.com/sbslab/modelica-sand/tree/7f6dc040106c6a21471c8f1d756ada0d49d9a3ec

### 12.4 OpenTerrace — physically relevant, but blocked by licensing and model-scope checks

Source inspection confirms:
- pure Python framework using a finite-volume method for transient packed-bed heat storage;
- 1-D domains include cylinder, block, sphere and hollow sphere;
- fluid and bed phases are modelled separately and coupled through a specified heat-transfer coefficient;
- custom bed substances can be defined from specific heat, density and thermal conductivity, so a sand property set can be supplied;
- its predefined bed substances are not a ready-made universal silica-sand product specification;
- the water property fit in the repository is documented as valid from 273 K to 373 K at 1 atm; do not extrapolate it to high-temperature service;
- source imports NumPy, Numba, SciPy, Matplotlib and tqdm; package/runtime compatibility and license of every dependency need checking.

Potential relevance: a stationary packed bed in a cylindrical geometry with a defined fluid/bed heat-transfer path is closer to many sand thermal-battery concepts than the current ESO lumped model.

Limitations to investigate: 1-D assumptions, radial/axial simplifications, heat-transfer coefficient treatment, wall boundary losses, pressure-drop model, and whether the model captures the actual pipe/air path envisioned by ESO.

**Hard stop:** the pinned repository's `LICENSE.txt` is GPL-3.0 while `pyproject.toml` says MIT. No shipping or integration until upstream resolves the conflict.

Sources: https://github.com/OpenTerrace/openterrace-python/tree/236ea5dde7e30db85367849f92645760823485b3 ; https://openterrace.github.io/openterrace-python/

### 12.5 EnergyPlus vs Modelica Buildings — both viable, different integration shapes

- EnergyPlus is a mature building simulation executable. Its stratified tank is designed for water heaters and chilled-water storage, with node-level outputs and internal substeps. It may be easiest to run as a separate headless process, but the executable/data footprint and setup of a minimal tank-only IDF need testing.
- Modelica Buildings has dedicated stratified tank models, including enhanced discretization and an internal heat-exchanger variant. It may offer more physical flexibility for custom systems, but requires a Modelica compiler/runtime or exported FMU and a tested FMI execution stack.
- Both have richer physical state than the current ESO one-node tank. Neither should be assumed numerically interchangeable: match tank volume, node count, ports, flow schedule, initial temperature profile, heat loss coefficients and timestep.

**Preliminary integration hypothesis:** create one minimal water-tank case in each engine. Compare the EnergyPlus headless workflow against a Modelica Buildings FMU workflow for setup friction, output access, run speed and Windows packaging. Choose one as the reference engine for the first adapter; keep the other as independent validation if practical.

Sources: https://energyplus.readthedocs.io/en/latest/guides/input-output-reference/1.24-group-water-heaters.html ; https://build.openmodelica.org/Documentation/Buildings.Fluid.Storage.html

### 12.6 Current preliminary candidate posture (not final selection)

| Candidate | Preliminary posture | Reason |
|---|---|---|
| SAM/PySAM | `REFERENCE_AND_POC` | Strong detailed PV/battery model and BSD-3-Clause; native Windows/runtime packaging untested |
| BREOS | `REFERENCE_AND_POC` | Python-native PV/battery pipeline, BSD-3-Clause; Python >=3.11.5 and opinionated App facade need testing |
| EnergyPlus | `REFERENCE_AND_POC` | Strong stratified tank model; standalone execution and minimal model setup untested |
| Modelica Buildings | `REFERENCE_AND_POC` | Strong stratified storage models and validation; FMU toolchain/runtime untested |
| Modelica Sand | `REFERENCE_ONLY` initially | High-temperature particle plant; likely not a direct low-temperature stationary-sand match; old Buildings dependency |
| OpenTerrace | `BLOCKED` | GPL/MIT conflict; physically relevant 1-D packed-bed framework but scope must be validated |

These labels describe the next audit action only. They are not final ADOPT/REJECT decisions.


### 12.7 BREOS battery coupling is a critical benchmark parameter

Inspection of the pinned BREOS `BatteryConfig` documentation shows:
- `coupling="dc"` is the default hybrid-inverter topology;
- `coupling="ac"` models a separate bidirectional battery inverter on the AC bus;
- charge and discharge power limits are defined at different physical boundaries for the two topologies;
- inverter conversion losses and AC/DC energy quantities therefore cannot be compared to ESO's current AC-coupled battery abstraction without an explicit mapping.

For the first ESO battery benchmark, either configure BREOS AC coupling and match the battery inverter parameters, or extend the fixture to model the DC-coupled topology in all compared engines. Never compare the default BREOS DC-coupled run directly with ESO's AC-side abstraction and call the difference model error.

Source: pinned `breos/battery.py` at https://github.com/Str4vinci/breos/blob/721b55d4332616ba9b543691ea2558f13a742a6b/breos/battery.py

### 12.8 OpenTerrace static source issue to reproduce

The pinned `openterrace.py` source appears to contain a defect in `Phase.select_h_coeff`: the method accepts `h_exp` but the body checks and uses a name `correlation` that is not defined in the method scope. This may raise `NameError` when configuring the heat-transfer coefficient.

This is a **static-source suspicion**, not yet a reproduced runtime bug. If the license is clarified and the project remains a candidate, add a minimal regression test calling `select_h_coeff(h_exp="constant", value=...)` before any integration decision.

Source: https://github.com/OpenTerrace/openterrace-python/blob/236ea5dde7e30db85367849f92645760823485b3/openterrace/openterrace.py


## 13. First executable integration proof-of-concept — NLR PySAM battery (2026-12-05)

A separate optional integration folder has been added:

- `integrations/sam/battery_smoke.py`
- `integrations/sam/requirements.txt`
- `integrations/sam/README.md`
- `.github/workflows/sam-poc.yml`

The POC pins `NLR-PySAM==8.0.0`, instantiates the SSC `Battery` model using `CustomGenerationBatterySingleOwner`, supplies deterministic hourly generation and manual-dispatch arrays for 8,760 timesteps, executes the native engine, and validates SOC output length and finite values.

A dedicated Windows GitHub Actions workflow installs the optional package in 64-bit CPython 3.11 and runs the POC. The package is not added to ESO's core dependencies. This isolates native binaries and optional runtime dependencies.

### Important updated PySAM compatibility finding

The current NLR PySAM repository metadata documents:
- PySAM version 8.0.0 (release notes dated 2026-07-22);
- CPython 3.9–3.14, 64-bit;
- Windows 10 x64 support;
- PyPI install name `NLR-PySAM`, import namespace `PySAM`.

Therefore, unlike BREOS, PySAM does **not** force ESO to raise its current Python minimum of >=3.10. A separate optional environment remains preferable for dependency isolation, but a Python-version mismatch is not the reason.

Sources:
- https://github.com/NatLabRockies/pysam
- https://github.com/NatLabRockies/pysam/blob/main/RELEASE.md
- https://nrel-pysam.readthedocs.io/en/main/overview.html
- https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html

### POC status and limitations

At the time of writing, files and a Windows workflow have been committed, but the workflow result has not yet been observed. Do not describe the POC as passed until its Actions run succeeds.

Even after a successful smoke test, this is only proof that the native SSC battery module can be installed and executed on Windows. It is not yet a numerical validation. The next step is to export and pin the instantiated SAM battery parameters and outputs, align them with ESO `BatterySpec` (capacity, power limits, AC/DC boundary, charge/discharge efficiency, SOC limits and initial SOC), and run the same prescribed time-series case through both models.

The current script follows the upstream PySAM custom-dispatch example. The exact dispatch semantics and output units must be checked against the pinned PySAM 8.0.0 docs and runtime output before building an ESO adapter.

### Work package update

- TI-01 (SAM/PySAM): **execution POC committed; waiting for Windows workflow result; numerical benchmark not started.**
- TI-02 through TI-06: static source audit only; no external runtime has yet been executed.


### 13.1 First Windows smoke test result

The initial PySAM workflow succeeded:
- Run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47448895847
- Job: `pysam-windows`, job ID `145445311083`
- Runner: Windows Server 2025 x64, CPython 3.11.9
- Package: NLR-PySAM 8.0.0
- 8,760 SOC samples returned; SOC min 15.0567%, max 55.0172%; average round-trip efficiency 94.5673%; maximum reported cycles 364.

The initial JSON labels mistakenly said fractions. PySAM's official docs specify both `batt_SOC` and `average_battery_roundtrip_efficiency` in percent; follow-up script changes correct the labels and capture the model's actual battery parameter values. See [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

**Interpretation:** this is a successful Windows native-engine execution test only. The reported efficiency is specific to the SAM default configuration and prescribed schedule, not a generic battery specification. No numerical comparison against ESO has yet been performed. The follow-up script's workflow must pass before treating the parameter export as verified.


### 13.2 Residential scale correction

The successful initial execution revealed that `CustomGenerationBatterySingleOwner` defaults to utility-scale values (240,000 kWh bank capacity; 62,500.1 kW AC charge; 57,600.1 kW AC discharge). This is not a suitable default for ESO's household/small-site benchmark. The initial run proves Windows SSC execution only; its output must not be used as a household reference.

The POC now uses `CustomGenerationBatteryResidential`, kW-scale generation/dispatch profiles and explicit guardrails (capacity <=100 kWh and charge/discharge power <=50 kW). The follow-up workflow must pass and its actual exported parameters must be inspected before we proceed to the ESO numerical comparison.

This correction is an example of why we inspect model inputs rather than trust the configuration name or a green smoke test.


### 13.3 Residential PySAM execution succeeded

The corrected residential configuration passed on Windows:
- Run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449235918
- Job ID: `145446461519`
- NLR-PySAM 8.0.0, Windows Server 2025 x64, CPython 3.11.9
- Configuration: `CustomGenerationBatteryResidential`
- Capacity 12.4564 kWh; maximum AC charge 5.19017 kW; maximum AC discharge 4.78326 kW
- AC-connected (PySAM `batt_ac_or_dc=1)); Li-ion chemistry code 1
- Initial SOC 50%; min/max SOC 30%/95%
- Observed SOC range 30.0013–73.9581%; average round-trip efficiency 93.1349%; 8,760 SOC samples.

This is now a valid household-scale engine execution baseline. The earlier `CustomGenerationBatterySingleOwner` run was utility scale (240 MWh) and is superseded; it is not used as a household reference.

Next work package is a controlled comparison with ESO `simulate_battery` using identical one-hour PV/load data and the exported SAM parameters. Since ESO currently uses constant efficiencies, any conversion from SAM's average round-trip efficiency to separate charge/discharge efficiencies must be labelled as an approximation. This comparison is diagnostic, not independent validation of the SAM model.


### 13.4 First ESO-vs-SAM battery diagnostic added

A separate script now exists at `integrations/sam/compare_eso_battery.py` and is called by the optional Windows workflow after the engine smoke test.

It:
- instantiates the same residential SAM Battery configuration;
- supplies the same 8,760-step PV and load profiles to SAM and ESO;
- supplies SAM's prescribed custom battery dispatch schedule (negative = charge, positive = discharge);
- exports the actual SAM capacity, AC charge/discharge power, AC connection mode, SOC bounds and initial SOC;
- maps the SAM average round-trip efficiency to a symmetric one-way ESO efficiency using its square root;
- compares the resulting 8,760 SOC trajectories using MAE, RMSE, maximum absolute deviation and mean signed deviation.

**This is deliberately classified as a diagnostic, not independent validation.** The ESO efficiency is derived from the SAM run's own average RTE, so the comparison is calibrated and cannot establish predictive accuracy or select SAM as a truth standard. It characterizes how the current constant-efficiency ESO model tracks a more detailed SAM model under a controlled dispatch case.

The current diagnostic has no universal pass/fail accuracy threshold. It reports deviations for engineering review; a later acceptance benchmark must define thresholds in advance and use independent product/measurement data or independently specified model parameters.

The workflow now runs both the native engine smoke test and the diagnostic comparison. The first run of this new comparison is pending at the time of this document update.


### 13.5 PySAM custom-dispatch mode correction

The first diagnostic run returned a very large SOC deviation (MAE 42.02 percentage points), but source inspection identified a test-harness error before treating it as a physical model difference:

- Current PySAM 8.0.0 docs say `batt_custom_dispatch` is required with `batt_dispatch_choice=2` (InputBatteryPower).
- `batt_dispatch_choice=3` is ManualDispatch and requires the separate `dispatch_manual_*` schedule fields.
- The initial scripts used choice 3 while assigning `batt_custom_dispatch`; therefore SAM was not demonstrably following the same prescribed schedule as ESO.

**The 42.02 pp comparison is invalid and must not be used as evidence of ESO model error.** The initial engine execution and extracted residential default parameters remain useful smoke-test evidence, but the prior RTE/SOC values are not accepted as results for the intended dispatch fixture.

Both scripts have been corrected to choice 2. The smoke test now asserts that SOC moves both above and below its 50% initial value, providing a basic check that the custom schedule causes both charge and discharge. The corrected Windows run is the next gate.

Primary reference: https://nrel-pysam.readthedocs.io/en/main/modules/Battery.html


### 13.6 Corrected PySAM custom-dispatch run and diagnostic result

The corrected Windows workflow succeeded:
- Run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449579586
- Job ID: `145447633532`
- NLR-PySAM 8.0.0, Windows Server 2025 x64, CPython 3.11.9
- `CustomGenerationBatteryResidential`, `batt_dispatch_choice=2` (InputBatteryPower)
- Capacity 12.4564 kWh; max AC charge 5.19017 kW; max AC discharge 4.78326 kW; AC-connected Li-ion; SOC limits 30–95%; initial SOC 50%.
- SAM observed SOC 30.00015–84.03766%; average RTE 91.79930%.

The diagnostic comparison against ESO on the same hourly PV/load fixture reported:
- SOC MAE 0.69193 percentage points;
- SOC RMSE 1.06269 percentage points;
- maximum absolute SOC deviation 3.27052 percentage points;
- mean signed deviation ESO−SAM −0.69193 percentage points.

**Interpretation:** close SOC tracking is encouraging but calibrated, not independent validation. ESO's symmetric one-way efficiency was set to the square root of SAM's own average RTE (0.95812). The comparison therefore evaluates the shape/state accounting of ESO after matching average losses; it does not independently verify the efficiency value. The total ESO discharge was 1,342.66 kWh versus 1,460 kWh commanded over the repeated profile, while ESO charge was 1,460 kWh.

The earlier 42.02 pp comparison used the wrong SAM dispatch mode and is invalid. The current PySAM 8.0.0 docs specify `batt_custom_dispatch` with `batt_dispatch_choice=2`; choice 3 is ManualDispatch and uses `dispatch_manual_*` fields. The scripts now use choice 2.

Detailed raw metrics and caveats: [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

Next: independent efficiency inputs/product data, multiple C-rates and SOC windows, temperature variation, energy-flow comparison and predeclared acceptance thresholds. No production adapter decision yet.


### 13.7 SAM energy-flow diagnostics inspected

The expanded diagnostic run also exported SAM flow data:
- annual charge 1,457.7505 kWh;
- annual discharge 1,338.2048 kWh;
- annual battery energy loss 119.5457 kWh;
- AC battery power range −0.99904 to +1.00000 kW;
- mean power during charge-command intervals −0.66564 kW and during discharge-command intervals +0.61105 kW.

This confirms the sign convention and that the prescribed input schedule actually caused both charge and discharge. ESO's corresponding totals were 1,460.0 kWh charged and 1,342.6568 kWh discharged. The difference is small in this calibrated case but still needs to be explained with a detailed per-step energy balance.

The reported `average_battery_conversion_efficiency_percent` equalled the average round-trip efficiency (91.7993%) in this run. Do not treat it as a separate one-way or cell-only efficiency without verifying the exact SSC definition and calculation path.


### 13.8 PVWatts V8 execution POC added

Added `integrations/sam/pvwatts_smoke.py` and wired it into the optional Windows workflow. It:
- instantiates `PySAM.Pvwattsv8.default("PVWattsNone")`;
- supplies an in-memory 8,760-hour synthetic weather dictionary with timestamps, DNI, DHI, GHI, dry-bulb temperature, wind speed and location metadata;
- sets an explicit 5 kW DC fixed-roof system, tilt, azimuth, losses and inverter parameters;
- checks finite hourly AC/DC outputs and positive annual AC energy.

This is strictly an execution/API plumbing test. The synthetic weather profile is not a real meteorological record and must not be used for a PV yield estimate or accuracy claim. The actual PV benchmark must use a pinned TMY/EPW or measured weather time series supplied identically to SAM and ESO.

The Windows workflow run for the new PVWatts test is pending at the time of this update. If it passes, TI-01 will have both battery and PV execution POCs; numerical PV comparison remains outstanding.


### 13.9 PVWatts V8 Windows smoke test passed

The optional Windows workflow succeeded with the new PVWatts V8 step:
- Run: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449950924
- Job ID: `145448883580`
- NLR-PySAM 8.0.0, Windows Server 2025 x64, CPython 3.11.9
- `PVWattsNone`, 5 kW DC fixed-roof system, 35° tilt, 180° azimuth, 14% losses
- 8,760 hourly AC/DC values returned and finite
- Annual AC output 4,369.3914 kWh; sum of hourly AC values 4,369.3914 kWh; integration difference 0.0000 kWh
- Peak AC 3,701.195 W; peak DC 3,857.707 W

Weather input was a deterministic synthetic in-memory 8,760-hour profile at metadata 49.5°N, 17.1°E, UTC+1, 250 m elevation. It is not real climate data and its energy result must not be used for any yield estimate.

This proves that PySAM PVWatts V8 can consume an in-memory hourly weather dictionary and return consistent hourly/annual outputs on the tested Windows runner. The next PV gate is a real pinned TMY/EPW or measured weather series, identical input mapping to SAM and ESO, and an hourly/annual comparison.

Detailed result: [PVWATTS_POC_RESULTS.md](../integrations/sam/PVWATTS_POC_RESULTS.md).
