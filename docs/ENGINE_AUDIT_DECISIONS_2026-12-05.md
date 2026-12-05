# External engine audit — decisions and next gates (2026-12-05)

**Repository:** `sirvan0010-alt/Energy-System-Optimizer-Pro`  
**Branch reviewed:** `feat/multi-technology-storage-core`  
**Reviewed head:** `f43eb75ff3b8b79303ba9769dbb80bdd033c1540`  
**Status:** source-level audit consolidated; SAM/PySAM and BREOS Windows execution POCs exist; EnergyPlus and Modelica runtime POCs remain outstanding.

This document consolidates the five requested engine reviews. It is an engineering decision record, not a claim that every engine has been numerically validated. Distinguish:
- **Source inspection:** code, docs, licence and architecture reviewed.
- **Execution POC:** package/model successfully started on a named runner.
- **Numerical validation:** same frozen physical inputs compared with an independent analytical, measured or validated reference.

A green CI or smoke test proves execution only.

## 1. Executive decision

| Candidate | Domain | Decision now | Why | What could change the decision |
|---|---|---|---|---|
| pvlib-python 0.16.1 | PV production calculations | **ADOPT** | BSD-3-Clause; Python library with documented PV performance models; already pinned in ESO core. Independent yield validation remains incomplete. | Reconsider only if maintenance, dependency or numerical evidence justifies a replacement. |
| NREL SAM / SSC / PySAM 8.0.0 | PV and battery reference | **REFERENCE_ONLY** | Strong documented PV and detailed battery models; BSD-3-Clause; Windows x64 execution POCs passed. Heavy/native runtime and SAM's own dispatch/economic assumptions make it unsuitable as the mandatory ESO core. | Promote to ADAPT for optional local reference worker after independent benchmark and packaging/redistribution audit. |
| BREOS 0.8.1 | PV, battery, ageing, economics | **REFERENCE_ONLY** | BSD-3-Clause and successful Windows smoke/accounting POC, but opinionated whole-workflow API, Python >=3.11.5, heavier dependencies and LFP-specific ageing assumptions. | Reconsider a narrow adapter only after a concrete capability gap and fair benchmark; no core dependency or production adoption now. |
| EnergyPlus 26.x | Stratified water tank / building context | **REFERENCE_ONLY** | Mature stratified hot-water storage with node-level dynamics, flow, conduction and inversion mixing. Headless executable is a plausible Windows worker, but no ESO POC yet and tank-only setup may be disproportionate. | Use as reference oracle after a minimal IDF case, reproducible node output extraction and packaging/runtime test. |
| Modelica Buildings 14.0.0 | Stratified water tank / HVAC | **REFERENCE_ONLY** | BSD-3-Clause family licence with additional conditions to preserve; detailed tank models are promising, but no FMU has been built or executed in ESO and compiler/runtime packaging is unproven. | Reconsider only after a minimal FMU runs reproducibly on clean Windows and its compiler/runtime redistribution is cleared. |
| Modelica Sand package | Silica-sand thermal storage | **REFERENCE_ONLY** | BSD-3-Clause, but small research package and README pins Buildings 9.0.0. Its reference system is a high-temperature particle/sand plant, not automatically a domestic low-temperature stationary store. | Only adapt a clearly reusable submodel after physical relevance and compatibility with the chosen Buildings/toolchain versions are demonstrated. |
| OpenTerrace | Transient packed-bed storage | **REJECT for distribution / BLOCKED** | Physically relevant 1-D finite-volume packed-bed framework, but upstream source has conflicting licence declarations: GPL-3.0 text in LICENSE.txt vs MIT metadata. | Reconsider only after written rights-holder clarification, corrected pinned source/release and legal review; separately validate physical model scope and suspected source issue. |

No external engine is approved as a mandatory production dependency. The lightweight ESO core remains the owner of scenario orchestration, dispatch policy, sizing/optimization, economics, reports and UI.

## 2. SAM / PySAM — PV and electrical batteries

### Findings
- NLR-PySAM 8.0.0 corresponds to SAM 2026.7.3 / SSC 308 (release date 2026-07-22).
- SAM's source and SSC are BSD-3-Clause; NLR explicitly permits redistribution and derivative software subject to the licence conditions. Preserve notices for SAM, PySAM, SSC and every bundled dependency.
- PySAM is a Python wrapper around SSC compute modules. It can run without the SAM graphical application; however native binaries, Python ABI, package footprint and redistribution still need release-specific Windows packaging tests.
- PV: use PVWatts V8 for a simple fixed-plane reference; use Detailed PV/PVWatts alternatives only when the model scope justifies the added inputs. Do not mix PVWatts and Detailed PV outputs as if they were the same physical model.
- Battery: SAM has detailed PV-battery and generic-system battery configurations, manual/custom dispatch, battery chemistry options and detailed voltage/temperature/degradation models. The simplified PVWatts battery is not the correct reference when detailed battery behavior is needed.
- SAM documentation states automatic sizing/dispatch features may use the REopt API. ESO offline mode must supply a local prescribed schedule and must not depend on cloud dispatch.
- The current corrected ESO diagnostic uses `batt_dispatch_choice=2` (InputBatteryPower) with `batt_custom_dispatch`. Choice 3 is ManualDispatch and uses different schedule fields. The earlier 42.02 percentage-point result from the wrong field/mode combination is invalid and withdrawn.
- Current ESO-vs-SAM SOC comparison reports MAE 0.69193 pp, RMSE 1.06269 pp, max deviation 3.27052 pp, but ESO efficiency was derived from SAM's own RTE. This is a calibrated diagnostic, **not independent validation**.
- PVWatts Windows POC used synthetic weather; annual energy integration matched the sum of hourly output, but synthetic data are not a yield estimate and not a real-weather validation.

### Decision
**REFERENCE_ONLY now.** Keep PySAM in its own optional workflow/environment. Do not put it in base dependencies or make SAM the canonical ESO dispatch engine. A future optional adapter can expose reference PV/battery results, but ESO retains its own normalized dispatch and optimization.

### Next proof
1. Freeze one real archived PVGIS TMY fixture and use exactly the same timestamped weather, module, orientation, losses and inverter assumptions in ESO and SAM.
2. Compare hourly DC and AC outputs, clipping and annual energy. Explain the current approximately 2% annual residual and peak-hour differences before choosing tolerances.
3. For battery physics, use independent manufacturer/datasheet values, not SAM-derived efficiency. Run prescribed AC-side charge/discharge profiles at multiple C-rates, SOC windows and temperatures; compare per-step stored-energy change, AC input/output, losses and residual.
4. Only after prescribed dispatch agrees, compare native dispatch policies separately. Different control policies are not a battery-physics error.

## 3. BREOS — PV, battery, ageing and economics

### Findings
- Audited stable release: BREOS 0.8.1 (2026-11-26), BSD-3-Clause; Python >=3.11.5.
- Core dependency set includes NumPy, pandas, pvlib, SciPy and threadpoolctl; optional features add other dependencies. ESO currently declares Python >=3.10, so BREOS must not silently raise the core minimum.
- BREOS uses pvlib as its PV modelling foundation and combines PV, battery dispatch, degradation, economics and emissions. Its own documentation distinguishes its composition/default choices from upstream pvlib.
- It supports both DC-coupled and AC-coupled battery configurations. Coupling changes the electrical boundary and conversion losses; default DC coupling cannot be directly compared with ESO's current AC-side battery abstraction.
- Its native battery ageing path is calibrated for LFP; do not generalize its ageing accuracy to all chemistries.
- Windows Server 2025 x64 / CPython 3.11.9 API smoke test passed on 168 synthetic hourly steps for both DC and AC coupling. PV DC and inverter AC ledger residuals were near floating-point round-off. This proves execution and those accounting identities only.
- The POC did not prove real-world PV yield, battery physical accuracy, degradation accuracy, optimizer quality or a shippable installer.
- Weather and load must be passed as frozen local inputs; the quick-start location workflow can fetch TMY weather and must not be used in an offline reproducibility benchmark.

### Decision
**ADAPT as an optional analysis/reference worker**, not as the ESO core or sole PV/battery engine. Reuse its API only behind an ESO-owned adapter and only for capabilities whose assumptions and boundaries are explicitly mapped. Do not merge BREOS dependencies into the core environment.

### Next proof
- Run a common, archived 8,760-hour weather/load fixture through BREOS, SAM and ESO.
- First compare PV production without battery. Then run a battery-only prescribed schedule. Finally run PV + load + battery with matched AC coupling and identical inverter boundary.
- Separate ageing and economic model comparisons from dispatch and PV production; don't accept an aggregate NPV match as proof of physical correctness.

## 4. EnergyPlus — stratified water storage

### Findings
- EnergyPlus documents stratified water tank objects for water heaters and hot/chilled thermal storage.
- The tank is divided into equal-volume nodes. Node balances include vertical conduction, inter-node fluid flow and temperature inversion mixing; substeps resolve shorter events.
- The model exposes node temperatures and source/use-side heat flows suitable for reference comparisons.
- This is materially more informative than ESO's current one-node water tank. It does not mean EnergyPlus is automatically the best production component for a small household application: it is a whole-building simulation engine, so a tank-only case may require nontrivial IDF, schedules, plant-loop and output configuration.
- The current public docs report a maximum of 10 nodes for the relevant stratified storage objects in the current reference. Match actual version-specific constraints when creating the fixture.
- EnergyPlus can be invoked as a headless executable, making a subprocess worker plausible. No EnergyPlus run, minimal IDF, output extraction or Windows packaging test is recorded in this repository yet.

### Decision
**REFERENCE_ONLY initially.** Build a minimal reproducible hot-water tank case as an independent reference. Do not bundle EnergyPlus in v1 until executable footprint, data files, run time, output extraction and redistributable notices are measured.

### Minimum reference cases
- WATER-A: no-flow cooling from uniform initial temperature; same geometry, volume, UA/skin loss, ambient temperature and initial state.
- WATER-B: charge/discharge with defined inlet temperatures, mass-flow schedules and port heights; compare node temperatures, top/bottom outlet temperature, useful heat, losses and energy closure.
- WATER-C: inversion/mixing event; document each model's mixing assumptions.
- Compare total thermal energy and useful delivered heat, not just a single averaged tank temperature.

## 5. Modelica Buildings — water tank and wider thermal system

### Findings
- Official project site reports Buildings Library 14.0.0 (2026-10-05), 3-Clause BSD and 3,000+ models/functions.
- Storage package includes `Stratified`, `StratifiedEnhanced`, `StratifiedEnhancedInternalHex`, ice storage and validation/examples.
- This is a component-oriented physical library and offers a natural path to connect a tank to pumps, valves, heat pumps and hydronic loops.
- Runtime is the main cost: source Modelica requires a supported compiler/solver. A Windows end-user app could run a precompiled FMU through a bundled FMI runtime, but FMU export, solver support, runtime licensing and binary dependencies must be verified for the exact model and toolchain. Do not assume any Modelica model can be exported to a self-contained FMU without compatibility work.
- A minimal FMU has not yet been created or executed by this repository.

### Decision
**ADAPT candidate for detailed thermal models; no production adoption yet.** Prefer a small ESO-specific tank model compiled/exported as FMU over asking end users to install OpenModelica or Dymola. Keep the existing Python one-node model as a fast screening fallback.

### Next proof
- Choose one tank component and one supported open-source compiler/solver version.
- Build a no-flow and charge/discharge model with 4–10 nodes.
- Export FMI 2.0 or FMI 3.0 only after verifying exact support; test on Windows x64 with no user-installed Modelica toolchain.
- Record FMU size, dependent DLLs, solver settings, startup time, runtime, memory and deterministic repeatability.

## 6. Modelica Sand — silica sand

### Findings
- The repository is a small Modelica package for silica-sand thermal energy storage in building/district heating systems and declares BSD-3-Clause.
- README references Modelica Buildings Library 9.0.0. Compatibility with current Buildings 14.0.0 is unproven and must not be assumed.
- The package describes a sand TES plant with primary equipment, subsystems and controls. The audited reference configuration is a high-temperature particle/sand system (around 1,200 °C nominal in the supplied review notes), not a direct ready-made model of a domestic stationary low-temperature sand store.
- It may contain reusable heat-transfer or storage equations, but adapting it to a domestic store could require meaningful geometry, material, flow-path and boundary-condition changes.
- No current-toolchain compilation, numerical benchmark or Windows FMU export is recorded.

### Decision
**REFERENCE_ONLY.** Do not adopt as the domestic sand battery model. Inspect individual submodels only if a concrete low-temperature use case maps to them. Keep ESO's lumped sand model explicitly labelled screening until a validated spatial model exists.

### Next proof
- Compile the package against its declared Buildings 9.0.0 dependency first.
- Identify the actual sand domain, heat-transfer medium, temperature range, geometry and controls.
- Compare with a separately defined domestic stationary tank case. If major rewrites are required, stop and build an ESO-owned reduced-order model from validated equations instead of inheriting the plant architecture.

## 7. OpenTerrace — packed-bed thermal storage

### Findings
- OpenTerrace is a Python finite-volume framework for transient packed-bed thermal storage. It separates fluid and bed phases and couples them through a heat-transfer coefficient; its documentation describes geometry/material/boundary-condition flexibility.
- This makes it physically more relevant to a packed-bed store than a lumped single-temperature sand model.
- It is not automatically a complete domestic sand-battery model. Confirm dimensional assumptions, axial/radial treatment, wall losses, fluid path, pressure drop, heat-transfer correlations, numerical stability and material property validity for the intended temperature range.
- **Blocking licence conflict:** at the audited source revision, `LICENSE.txt` contains GPL-3.0 text while `pyproject.toml` and PyPI metadata state MIT. The package metadata cannot safely override the contradictory checked-in licence. Do not vendor, bundle, link into the distributed app or treat process isolation as a legal workaround.
- Static review also suspected a possible undefined `correlation` reference in `Phase.select_h_coeff`; this has not been reproduced and must not be described as a confirmed runtime bug.

### Decision
**REJECT for distribution / BLOCKED pending upstream clarification.** No dependency addition or integration. Reconsider only if maintainers clarify the authoritative licence in writing for a pinned commit, correct the source repository and provide an unambiguous release; then re-audit dependencies and physics.

## 8. Common architecture decision

Use a **modular monolith with ESO-owned adapters**. UI, optimizer and domain logic must not import specialist engines directly.

- Core: project schema, resource/load chronology, dispatch, optimizer, tariff/economic calculations, reports and model-fidelity labels.
- Optional workers: PySAM/SSC, BREOS, EnergyPlus and FMU runtime. Each worker is pinned and independently installable/testable.
- Keep optional engines off the base dependency list. Core calculations must work offline without any of them.
- Use a versioned request/result contract. Minimum fields:
  - schema version, scenario ID, engine ID/version/commit, model ID;
  - UTC timestamps, timezone metadata, interval duration and interval convention;
  - explicit distinction between interval-average power and interval energy;
  - initial and final states, control schedule and boundary conditions;
  - unit-tagged values: kW_e, kWh_e, kW_th, kWh_th, kWh_LHV, °C, kg/s, Pa;
  - input provenance, hashes, uncertainty/confidence and all retained defaults;
  - per-step outputs, state trajectories, conversion/standing losses, unmet load, curtailment and balance residuals;
  - warnings, unsupported features, solver diagnostics, runtime and reproducibility metadata.
- Reject duplicate timestamps, unapproved gaps, NaN/Inf, mismatched array lengths and invalid physical values. Never silently interpolate or resample.
- A thermal store remains a thermal store. No kWh_th may be counted as electricity without a separately modelled heat-to-power conversion path and losses.
- A missing optional engine must produce an explicit capability warning, not silently switch to a different physical model.

## 9. Windows distribution decision

- The v1 installer should contain the ESO app, its small Python/runtime payload, essential UI/core dependencies, and a tested launcher.
- Do not bundle full SAM desktop, EnergyPlus, OpenModelica/Dymola or research packages by default.
- Offer optional engine packs or a local worker download with pinned versions, hashes, licences/notices and offline cache. The user should not need a developer toolchain.
- If an FMU is used, bundle only the tested FMU and its required FMI runtime/binaries, after licence and redistribution review.
- Measure installer size, cold-start time, peak RAM, simulation wall time, offline behavior, antivirus false positives and upgrade/uninstall behavior on a clean Windows 10/11 x64 VM.
- Do not claim "no dependencies" if the installer actually contains a private runtime or native libraries; explain that these are bundled.

## 10. Revised execution order after Grok and Claude review

The previous five-iteration sequence is superseded by this order. The current repository already contains part of the electrical/thermal dispatch and residual work; do not duplicate completed code.

### Step 1 — Close optimizer and energy-balance gaps
- Preserve a configured thermal plant, grid limits, dispatch order and outdoor-temperature profile when evaluating storage-size candidates.
- Expose grid import/export and maximum electrical/thermal residuals in optimizer result rows.
- Test explicit cases with grid-fed heat pump, resistance boiler and LPG backup.
- Run deterministic randomized integrated scenarios and require per-step/whole-run balance residuals below the agreed numerical tolerance.
- Keep the 250 EUR/kWh_th unmet-heat penalty, but ensure candidate simulations include the actual heat-source configuration when the user has one. If no heat source is supplied, report unmet heat transparently; do not pretend storage-only candidates can heat the building.

### Step 2 — Windows packaging spike
- Test the existing Streamlit/core prototype on a clean Windows x64 VM with no Python and no internet.
- Record installer/portable bundle size, cold start, peak RAM, simulation runtime, offline behavior, install/uninstall and SmartScreen observations.
- Decide whether the present Streamlit packaging path is viable or whether a desktop GUI migration should be planned. Do not start a full GUI rewrite before this evidence.

### Step 3 — PV production benchmark and independent checks
- Use archived PVGIS ERA5 TMY, pvlib 0.16.1 and PySAM 8.0.0 with exact pinned fixture hashes and explicit parameter mappings.
- Existing diagnostic: Variant A (Hay-Davies/SAPM) is -5.3083% annual vs SAM; Variant B (Perez/SAM-NOCT) is +1.9937%. Variant B hourly AC RMSE is 27.92 W and peak difference is 20.48 W; these are cross-engine diagnostic values, not independent accuracy claims.
- Decompose remaining differences; add analytical cases and freeze acceptance criteria before any further tuning. Do not calibrate pvlib to SAM as if SAM were ground truth.

### Step 4 — Independent battery validation
- Use independent manufacturer/datasheet parameters, not SAM-derived efficiencies.
- Test at least 0.1C, 0.5C and 1C; two SOC windows; two temperatures; controlled AC-side charge/discharge and a PV/load case.
- Investigate the systematic SOC residual in the previous calibrated diagnostic. Keep that diagnostic labelled calibrated and non-independent.

### Step 5 — ESO-owned multi-node water tank
- Implement the product model in ESO first: stratification, node energy states, inlet/outlet flows, conduction, standing losses and mixing.
- Validate no-flow cooling against analytical solutions and conservation invariants.
- Use EnergyPlus WATER-A/WATER-B as a one-time reference oracle after the ESO model is testable; do not make EnergyPlus the product runtime.
- Defer Modelica Buildings FMU, Modelica Sand and OpenTerrace until this step passes. OpenTerrace remains blocked by its MIT/GPL source conflict.

### Later, not on the critical path
- Modelica FMU: optional independent reference only after a reproducible Windows x64 FMU and runtime/licence audit.
- Modelica Sand: investigate the declared Buildings 9.0.0 compatibility and physical mapping to domestic stationary sand storage.
- OpenTerrace: request written rights-holder clarification and corrected upstream licence declarations; do not integrate based only on PyPI MIT metadata.
- Project-document import: design-only backlog item; no implementation during the current validation work.

## 11. External independent review

- **Grok:** use `docs/EXTERNAL_AI_REVIEW_TASKS.md` Task A. Grok can inspect the repository links and should return a critical PV/battery review with pinned source citations.
- **Claude:** Claude cannot access this GitHub repository in the user's setup. Upload `docs/CLAUDE_REVIEW_BUNDLE_2026-12-05.md` as a file together with `docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md`. The bundle contains the source excerpts and context Claude needs; do not give Claude only a GitHub URL. Ask Claude to review the bundle, not to assume it has read the live repository.
- External reviews are advisory. Resolve disagreements against primary source, pinned code and reproducible tests; do not merge code solely because an AI reviewer recommends it.

## 12. Primary sources

- SAM open source/licence: https://sam.nlr.gov/sam-open-source.html
- SAM battery models: https://sam.nlr.gov/battery-storage/
- PySAM 8.0.0 / SAM 2026.7.3 / SSC 308: https://pypi.org/project/NLR-PySAM/8.0.0/
- PySAM SDK overview: https://sam.nlr.gov/software-development-kit-sdk/pysam.html
- BREOS docs: https://breos.readthedocs.io/en/latest/
- BREOS release: https://github.com/Str4vinci/breos/releases/tag/v0.8.1
- EnergyPlus stratified tank reference: https://energyplus.readthedocs.io/en/v26.2.0/guides/input-output-reference/1.24-group-water-heaters.html
- Modelica Buildings v14.0.0 and BSD-3-Clause: https://simulationresearch.lbl.gov/modelica/
- Modelica Buildings storage components: https://simulationresearch.lbl.gov/modelica/releases/v14.0.0/help/Buildings_Fluid_Storage.html
- Modelica Sand: https://github.com/sbslab/modelica-sand
- OpenTerrace repository: https://github.com/OpenTerrace/openterrace-python
- OpenTerrace documentation: https://openterrace.github.io/openterrace-python/

**Final caveat:** the audit covers source/documentation and the execution POCs explicitly listed above. It does not establish independent physical validation for PV, battery, water or sand models, and it does not establish a production-ready Windows installer.
