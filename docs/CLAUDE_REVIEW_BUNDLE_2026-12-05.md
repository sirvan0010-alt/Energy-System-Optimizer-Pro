# Claude review bundle — Energy-System-Optimizer-Pro
Generated from GitHub branch feat/multi-technology-storage-core.
This is a frozen text snapshot for external review. It is not a replacement for checking the live repository.
Review prompt is included first. Source files follow with their exact repository paths.
Do not assume the files are mutually consistent beyond this snapshot; identify contradictions and missing evidence.
Do not edit the repository. Do not claim to have executed code.



========================================================================================
FILE: docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md
========================================================================================

# Jediný externí kritický review — Energy-System-Optimizer-Pro

Jsi nezávislý seniorní reviewer energetického modelování, fyzikálních simulací, Python/Windows distribuce a open-source licencí. Nechci potvrzení našeho plánu. Chci najít jeho slabiny a doporučit lepší postup.

## Repo a aktuální stav
- Repo: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro
- Větev: feat/multi-technology-storage-core
- PR #1: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1 (open, draft; neslučovat)
- Aktuální head při přípravě zadání: f58b597b90b996f4c22ea07a647a83372ec92c8b
- Zásadní dokument: docs/TECHNICAL_INTEGRATION_PLAN.md
- Detailní předání: docs/AI_HANDOFF.md
- Audit: docs/ENGINE_INTEGRATION_AUDIT_2026-12-05.md
- POC výsledky: integrations/sam/POC_RESULTS.md, integrations/sam/PVWATTS_POC_RESULTS.md, docs/BREOS_POC_RESULTS_2026-12-05.md

## Cíl produktu
Bezplatná, open-source, vendor-neutral Windows desktop aplikace pro návrh a optimalizaci energetických systémů rodinných domů, chat, malých provozů a off-grid objektů. Uživatel nemá instalovat Python ani vývojářské nástroje. Aplikace má kombinovat FVE, baterie, tepelná čerpadla, elektrickou a tepelnou akumulaci, řízení, ekonomiku a chronologickou autonomii. Jádro musí zůstat lehké a použitelné offline; těžké výpočtové enginy mohou být volitelné. Vodík je výslovně a trvale mimo rozsah projektu — nenavrhuj jej ani jako alternativu.

## Dosavadní ověřené skutečnosti
- Hlavní CI (testy + Ruff), volitelný BREOS smoke test a volitelný SAM/PySAM smoke test pro aktuální head f58b597b90b996f4c22ea07a647a83372ec92c8b skončily úspěšně. To potvrzuje běh testů a instalaci/spuštění na Windows runneru, nikoli fyzikální validaci.
- NLR-PySAM 8.0.0: Windows x64 / CPython 3.11.9. Běží rezidenční bateriový model a PVWatts V8. Bateriový SOC diagnostický test měl MAE 0,69193 procentního bodu, ale účinnost ESO byla odvozena z RTE SAM — výsledek je kalibrovaná diagnostika, nikoli nezávislá validace. PVWatts test používal syntetické počasí, nikoli skutečný TMY.
- BREOS 0.8.1: Windows x64 / CPython 3.11.9. Smoke test PV + baterie proběhl pro DC i AC coupling na 168 h syntetických dat. Kontroly účetních energetických bilancí prošly, ale nejde o ověření fyzikální přesnosti.
- ESO deklaruje Python >=3.10, BREOS vyžaduje >=3.11.5. BREOS proto nesmí bez rozmyslu zvýšit minimální verzi jádra.
- Současný vlastní model vody je jednouzlový; písek je lumped model. Tyto modely jsou jen baseline, nikoli detailní fyzikální návrh.
- EnergyPlus nabízí stratifikovaný vodní zásobník; Modelica Buildings má stratifikované tanky a vyžaduje kompilátor/solver nebo FMU runtime.
- Modelica Sand má deklarovanou závislost na Buildings 9.0.0 a je nutné ověřit kompatibilitu i relevanci pro domácí stacionární nízkoteplotní zásobník.
- OpenTerrace má konflikt licence: LICENSE.txt obsahuje GPL-3.0, pyproject.toml/PyPI uvádí MIT. Je blokován pro distribuci do vyjasnění autorem.
- Žádný externí engine zatím není schválen pro produkční distribuci.

## Plán, který máš zkritizovat
1. Ověřit SAM/PySAM a BREOS pro PV a baterie.
2. Ověřit EnergyPlus a Modelica Buildings pro vodní nádrž.
3. Ověřit Modelica Sand a OpenTerrace pro písek.
4. Provést reprodukovatelné benchmarky se stejnými vstupy, jednotkami, časem a hranicemi energetických toků.
5. Teprve poté navrhnout ESO-owned normalizované adaptéry.
6. Nad adaptéry postavit vlastní chronologický dispatch, optimalizaci, ekonomiku a uživatelské rozhraní.
7. Těžké enginy držet mimo povinné závislosti a pro Windows distribuci změřit velikost, výkon, paměť a provoz bez internetu.

## Tvoje jediná hlavní otázka
**Je tento technický a produktový plán správně navržený, v jakých bodech je chybný nebo zbytečně složitý a jaký je nejkratší bezpečný a technicky obhajitelný postup od současného stavu k funkční bezplatné Windows aplikaci?**

Odpověz jako jeden ucelený nezávislý audit. Konkrétně:
1. Zhodnoť, zda má smysl integrovat SAM i BREOS, nebo zvolit jeden engine; odděl PV, bateriovou fyziku, dispatch a ekonomiku.
2. Zhodnoť, zda je vhodnější EnergyPlus, Modelica Buildings, nebo jiný existující open-source model pro domácí stratifikovanou vodní nádrž. Posuď headless Windows provoz a distribuci.
3. Zhodnoť relevanci Modelica Sand pro stacionární zásobník a OpenTerrace pro packed-bed. U OpenTerrace neobcházej licenční konflikt.
4. Prověř, zda je pořadí prací správné. Navrhni konkrétní rozhodovací brány a co lze bezpečně odložit.
5. Navrhni nejmenší realistický benchmark, který přinese skutečný důkaz kvality — nikoli jen další smoke test. Uveď přesná vstupní data, hranice, metriky a předem stanovené tolerance.
6. Navrhni jednoduchou, ale dlouhodobě stabilní integrační architekturu a verzovaný kontrakt mezi jádrem a volitelnými enginy. Upozorni na jednotky, časové značky, stavové proměnné, intervalové vs okamžité výkony, chybové stavy a reprodukovatelnost.
7. Kriticky zhodnoť Windows instalátor pro uživatele bez Pythonu. Co má být součástí balíčku, co oddělený worker a co volitelné stažení?
8. Uveď licence a redistribuční rizika jen podle konkrétních primárních zdrojů a přesných verzí/commitů.
9. Dej závěrečné rozhodnutí ADOPT / ADAPT / REFERENCE_ONLY / REJECT pro každý engine.
10. Sepiš konkrétní roadmapu na 3–5 následujících technických iterací. Každá iterace musí mít měřitelný výstup a kritérium dokončení.

## Pravidla pro review
- Needituj repozitář a netvrď, že jsi něco spustil, pokud jsi to skutečně nespustil.
- Rozlišuj source inspection, publikovanou validaci a vlastní numerický test.
- U každého důležitého tvrzení připoj primární zdroj, verzi a pokud možno immutable commit/tag.
- Nepřidávej další knihovny jen proto, že existují. Uveď jejich konkrétní přínos a cenu v komplexitě.
- Nezaměňuj roční energetickou bilanci za hodinovou autonomii.
- Nezaměňuj tepelnou energii (kWh_th) s elektrickou (kWh_e).
- Nepovažuj shodu dvou modelů za důkaz správnosti, pokud oba nemají nezávislou referenci.
- Pokud jsou podklady nedostatečné, napiš přesně co chybí a navrhni nejmenší ověřovací experiment.
- Buď přísný. Lepší je doporučit zjednodušení nebo vyřazení kandidáta než rozšiřovat projekt bez důkazu.

Výstup má být v češtině nebo angličtině, strukturovaný, s jednoznačným doporučením a bez obecných marketingových frází.


========================================================================================
FILE: docs/TECHNICAL_INTEGRATION_PLAN.md
========================================================================================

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



========================================================================================
FILE: docs/AI_HANDOFF.md
========================================================================================

# AI HANDOFF — Energy-System-Optimizer-Pro

> Tento dokument je trvalý kontextový předávací záznam pro další AI asistenty, vývojáře a přispěvatele. Obsahuje projektový záměr, závazná rozhodnutí, stav implementace, známá omezení, konkurenční průzkum a doporučené další kroky. Při pokračování práce jej nejprve celý načtěte. Nezaměňujte plánované funkce za hotové a neprezentujte neověřené výpočty jako validované.

**Repozitář:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro  
**Vlastník:** `sirvan0010-alt`  
**Záznam aktualizován:** 2026-12-05  
**Aktuální vývojová větev:** `feat/multi-technology-storage-core`  
**Pull Request:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1  
**Stav PR při poslední kontrole:** open, draft, nemerged, mergeable  
**Head SHA při poslední kontrole:** `2641eee17627eca1652efec00d9cbeb2ba16b5ef`  
**Base:** `main`  
**DŮLEŽITÉ:** PR není sloučen do main. Neměnit main ani neslučovat PR bez výslovného souhlasu vlastníka.

---

## 1. Produktový záměr

Energy-System-Optimizer-Pro má být bezplatný, vendor-neutral open-source energetický návrhový a optimalizační software pro rodinné domy, chaty, malé provozy, pozemky/ostrovy a off-grid systémy.

Cílem je hotová samostatně instalovatelná Windows aplikace, aby uživatel nemusel instalovat Python ani vývojářské nástroje.

Uživatel chce, aby:
- si uživatel sám vybral technologie;
- program navrhl výkony, kapacity a počty zařízení;
- porovnal ekonomiku a technické varianty;
- navrhl automatizaci;
- šel použít bez programování;
- měl lokální/offline režim;
- zůstal bezplatný a open-source;
- případně projekt vydělával přes dobrovolné příspěvky, sponzoring, placenou podporu, zakázkové úpravy a integrace.

### 1.1 Technologie v rozsahu

**Výroba:**
- FVE;
- solární termika;
- vítr;
- mikrohydro;
- biomasa/bioplyn (pouze s řádným modelováním paliva).

**Elektrická a tepelná akumulace:**
- LFP/Li-ion;
- NMC;
- Li-pol;
- sodium-ion;
- olověné baterie;
- průtokové baterie;
- tepelná akumulace vody;
- písek;
- PCM;
- sezónní akumulace.
- EV/V2H/V2G pouze při ověřené kompatibilitě.

**Vytápění/chlazení:**
- tepelná čerpadla;
- dřevo;
- pelety;
- elektřina;
- hybridní systémy.

**Automatizace:**
- Home Assistant;
- Loxone;
- Siemens LOGO!/S7;
- Modbus;
- MQTT;
- další PLC/EMS;
- případně žádná automatizace.

Technologie se mají vybírat režimy **Auto / Prefer / Required / Existing / Exclude**.

Poloha se zadává adresou, mapovým bodem nebo souřadnicemi; uživatel potvrzuje mapový pin. Nesmí se automaticky používat GPS bez vědomí uživatele.

Samostatný režim off-grid / 100% obnovitelný systém.

Ekonomika: CAPEX, OPEX, návratnost, LCOE, citlivost.

Výstupy: srozumitelné varianty, výpočty, grafy, technický report a návrh automatizace.

### 1.2 Závazné rozhodnutí: vodík je z projektu odstraněn

Uživatel požaduje **vodík úplně odstranit** z vlastního projektu, protože jej považuje za výbušný. V žádné podobě vodíkovou akumulaci v našem programu nenabízet ani nepřidávat, pokud výslovně nezmění rozhodnutí.

Místo vodíku má být vodní tepelná akumulační nádrž, dimenzování objemu, výkonu ohřevu, tepelných ztrát a simulace teploty.

Při úpravách dokumentace, UI, modelů, testů a roadmapy kontrolovat, že se vodík znovu neobjevil jako doporučená nebo volitelná technologie. Pokud se v historickém kontextu zmiňuje, musí být jasně uvedeno, že je z rozsahu projektu vyloučen.

---

## 2. Fyzikální a technická pravidla — nepřekračovat

1. Rozlišovat roční podíl OZE, roční soběstačnost, hodinovou/chronologickou autonomii, autonomii kritických zátěží, dobu výdrže při výpadku a závislost na dováženém palivu.
2. Roční bilance není skutečná autonomie; letní přebytky nelze virtuálně přenést do zimy.
3. Tepelné úložiště není elektrická baterie. Písek a voda ukládají teplo, nikoli přímo elektřinu. Výroba elektřiny z tepla musí modelovat konverzní technologii a její ztráty.
4. LFP je podskupina Li-ion; konkrétní chemie a zařízení vyžadují konkrétní parametry a certifikaci.
5. Li-pol popisuje konstrukci článku a neidentifikuje jednoznačně katodovou chemii.
6. Vítr nelze doporučovat jen podle regionálního průměru; mikro-lokalita, výška a překážky jsou zásadní.
7. Hydro nelze doporučovat jen z mapy/přítomnosti potoka; nutný průtok, spád, sezónnost, ekologický průtok a povolení.
8. Off-grid model musí počítat hodinové/multi-year profily, SOC, výkony, ztráty, degradaci, extrémy, výpadky 3/7/14/30 dní a load shedding.
9. Nepředstírat absolutní neomezenou nezávislost při libovolném počasí bez paliva či jiných zdrojů.
10. Každý výsledek označit podle úrovně jistoty: orientační screening, simulační odhad, návrhový výpočet nebo validovaný model. Nikdy nezaměňovat zjednodušený model za certifikovaný návrh.
11. Výpočty musí být chronologické, pokud výsledek závisí na časovém průběhu výroby a spotřeby. Roční součty nestačí pro baterii, autonomii ani řízení.
12. Všechny modely musí mít explicitní jednotky, validaci rozsahů, dokumentované předpoklady a testy hraničních vstupů.

---

## 3. Původní stav repozitáře před aktuální implementací

Před implementací:
- Python package `eso`;
- Streamlit aplikace;
- základní roční screening;
- jednoduché dataclasses;
- 5 jednotkových testů;
- GitHub Actions s testy a Ruff lintem;
- geolokace, hodinová simulace, optimalizační solver a off-grid simulace nebyly implementovány.

Známé problémy původního stavu:
- Výpočet „direct screening“ soběstačnosti používal `min(roční výroba FVE, roční spotřeba)`, ignoroval časový souběh výroby a spotřeby.
- FVE používala pevné předpoklady 950 kWh/kWp/rok a 0,20 kWp/m².
- Tepelné čerpadlo mělo konstantní COP 3.
- Automatizace byla pouze základní konfigurační výstup.

Tyto zjednodušení nesmí být prezentovány jako skutečný návrh systému.

---

## 4. Aktuální vývojová větev a PR

Větev: `feat/multi-technology-storage-core`

Pull Request #1:
https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1

PR je otevřený jako draft a není sloučen do `main`.

### 4.1 Implementované části

#### `eso/advanced_storage.py`
- chemické předvolby LFP, NMC, Li-polymer;
- písek: tepelná kapacita, geometrie válce, hmotnost, objem, plocha a orientační tepelné ztráty;
- voda: `WaterTankSizing`, `size_water_tank`, `WaterTank`, `WaterTankHour`, `WaterTankSimulation`, `simulate_water_tank`;
- vodní nádrž počítá hmotnost a objem podle užitečné tepelné kapacity a teplotního rozdílu, průběh teploty, ohřevný výkon, výkon výměníku a ztráty přes jednoduchý jednouzlový model.

#### `eso/system.py`
- integrovaný hodinový dispatch FVE, elektrické spotřeby, baterie, písku, vodní nádrže, tepelné spotřeby a sítě;
- časově proměnlivá dostupnost sítě;
- konečné prohledávání kombinací kapacit baterie, písku a vody;
- návrhová koncepce automatizace, vstupní/výstupní body a bezpečnostní interlocky (např. nezávislé ochrany přehřátí, hygiena/Legionella, anti-islanding).

#### Testy a příklad
- `tests/test_system_advanced.py`;
- `examples/storage_comparison.py`.

#### Dokumentace
- `docs/STORAGE_MODELS.md` popisuje zjednodušené modely a omezení.

### 4.2 Streamlit stránka Storage Laboratory

Přidán soubor `app/pages/1_Storage_Laboratory.py`:
- vodní nádrž: objem, teplotní rozsah, okolní teplota, výkon ohřevu a výměníku, ztráty, počáteční teplota, hodinové profily nabíjení/odběru, simulace výsledné teploty a ztrát;
- písková akumulace: hmotnost, objem, průměr válce;
- baterie: tabulka chemických předvoleb.

Opraven parser profilů, aby akceptoval čárky/středníky.

README a GETTING_STARTED aktualizovány, aby popsaly novou laboratoř a její omezení.

Validace v `advanced_storage.py` a `system.py` zpřísněna pro nefinite hodnoty.

Testy přidány na non-finite vstupy.

### 4.3 Co implementováno není

V `app/Home.py` se původní konfigurátor stále opírá o annual screening. Nová Storage Laboratory je oddělená stránka, nikoliv kompletně integrovaný projektový workflow.

PR file list při poslední kontrole:
- `README.md`
- `app/Home.py`
- `app/pages/1_Storage_Laboratory.py`
- `docs/DISTRIBUTION.md`
- `docs/GETTING_STARTED.md`
- `docs/OFFGRID_INDEPENDENCE.md`
- `docs/PRODUCT_VISION.md`
- `docs/ROADMAP.md`
- `docs/STORAGE_MODELS.md`
- `eso/advanced_storage.py`
- `eso/analysis.py`
- `eso/config.py`
- `eso/storage.py`
- `eso/system.py`
- `examples/storage_comparison.py`
- `tests/test_storage.py`
- `tests/test_system_advanced.py`

---

## 5. CI a stav ověření — velmi důležité

Původní CI běh pro commit `5b7980436513e64dcedbca6f558011d8cd3f4693`, run ID `47315626297`, job ID `144981795368`:
- testy prošly (15 passed);
- Ruff lint selhal kvůli pěti chybám import ordering/style.

Provedeny opravy v:
- `app/Home.py`;
- `eso/advanced_storage.py`;
- `eso/analysis.py`;
- `eso/system.py`;
- `tests/test_system_advanced.py`.

Další testy pro non-finite inputs byly přidány.

Aktuální branch head při poslední kontrole: `2641eee17627eca1652efec00d9cbeb2ba16b5ef`.

Ověřené výsledky:
- CI push pro předchozí code head `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4`: PASS, run `47451735136` (tests + Ruff lint).
- BREOS 0.8.1 Windows smoke + PV DC/inverter energy-balance assertions pro commit `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4`: PASS, run `47451735074`, job `145454965580`.
- SAM/PySAM Windows workflow pro commit `7916d3106d82ecb25c5c944d803d101105420341`: PASS, run `47451575562`.
- Aktuální head `2641eee17627eca1652efec00d9cbeb2ba16b5ef` obsahuje po posledním úspěšném code headu pouze dokumentační aktualizace. Jeho CI, BREOS a PySAM PR reruny byly při poslední kontrole stále `in_progress` (runy `47452036744`, `47452036918`, `47452036754`; push CI `47452030726`); nesmí se tvrdit, že latest-head checky už prošly.

Předchozí chyba Ruff import ordering/style byla opravena. Aktuální poslední známý úspěšný CI pro code head `a02cc83...` zahrnuje testy i lint. PR zůstává otevřený jako draft a není sloučen do `main`.

PR popis rovněž uvádí:
- jde o experimentální screeningové modely, nikoli certifikované návrhové výpočty;
- Streamlit UI zatím není propojeno s novými API;
- bateriové předvolby jsou ilustrativní, nikoli garance výrobce;
- písek je lumped thermal model;
- nádrž zatím nemodeluje stratifikaci, potrubní ztráty, průtok a hydraulický návrh;
- kandidátní search není globální optimalizátor ani lifecycle cost model;
- location/weather/PV, integrace TČ, kalibrace stárnutí, multi-year off-grid validace a nasazená PLC logika jsou budoucí práce.

---

## 6. Známá technická omezení aktuálních modelů

### 6.1 Vodní nádrž
- Model v `advanced_storage.py` je jednouzlový, neřeší stratifikaci, míchání, potrubní ztráty, recirkulaci, průtoky, výměník/teplotní spád, tlak, expanzní nádobu, hygienu vody, Legionellu ani ochranu proti opaření.
- Integrovaný model v `system.py` reprezentuje vodu pomocí kWh_th, charge/discharge kW_th a denní frakční ztráty; detailní model teploty nádrže je samostatná API.
- Ohřev elektřinou je zjednodušeně přes `electric_heater_efficiency`; je třeba v budoucnu oddělit odporové topné těleso od TČ a dalších zdrojů tepla.
- Bezpečnostní ochrany musí být nezávislé na softwarové automatizaci. Model nesmí vytvářet dojem, že simulace nahrazuje projekt, tlakové zkoušky, revizi nebo hygienické posouzení.

### 6.2 Písková akumulace
- Písek je zjednodušený lumped model bez teplotních gradientů, tepelných mostů a konstrukčního návrhu.
- Budoucí model má zohlednit packed-bed geometrii, rozložení teplot, přenos tepla, médium pro přenos tepla, izolaci, tepelné mosty, cyklování a bezpečnost konstrukce.

### 6.3 Optimalizace a systém
- Optimalizace je konečné prohledávání kandidátů, nikoli globální solver ani lifecycle ekonomický model.
- UI není propojené s hlavním konfigurátorem.
- Geolokace/PVGIS/pvlib, detailní TČ, multi-year off-grid validace a PLC deployment nejsou hotové.
- Výsledný Windows instalátor ještě neexistuje.

---

## 7. Celosvětový konkurenční průzkum

Byl proveden rozsáhlý webový průzkum relevantních programů. Závěr: konkurence existuje a některá řešení jsou velmi vyspělá; náš projekt nemá být prezentován jako „první takový program“.

Nejbližší konkurenti jsou PEGE Energy Sim a BREOS. Pro specifickou akumulaci existují specializované open-source modely pískových a vodních zásobníků. Potenciální diferenciace je integrovat elektrickou a tepelnou akumulaci do uživatelsky jednoduchého, bezplatného Windows návrháře pro domácnosti a malé objekty, s reálnou hodinovou a víceletou simulací.

### 7.1 Přímí konkurenti

#### 1. PEGE Energy Sim
- Open-source multi-platform software.
- Od domácností po energeticky náročný průmysl.
- PVGIS, BESS baterie, spotové ceny, EMS, tepelné čerpadlo, topení/chlazení/TUV, EV, off-grid a weak-grid s generátorem.
- Stránka uváděla v0.3 (104 MB), nová Python verze zahájena 2026-09-28, instalace pro Linux, macOS, Windows, Android.
- Velmi přímý konkurent celkovým rozsahem.
- Zdroj z průzkumu: `turn692127search0`.
- Odkazy:
  - https://www.pege.org/energy-sim/
  - https://github.com/pegefounder/energy-sim

#### 2. BREOS (Building Renewable Energy Optimization Software)
- Open-source BSD-3-Clause, Python ≥3.11, stránka uváděla v0.7.0.
- FVE + baterie, PVGIS weather, hourly/15-minute profiles, pvlib model, multi-array roofs, battery aging, NPV, LCOE, Monte Carlo, NSGA-II multi-objective sizing, emissions.
- Velmi přímý konkurent pro FVE/baterie a ekonomiku, ale nezahrnuje komplexní více-technologickou tepelnou akumulaci.
- Zdroje z průzkumu: `turn692127search2`, `turn692127search3`.
- Odkazy:
  - https://www.verlantis.com/breos
  - https://github.com/Str4vinci/breos

#### 3. NREL System Advisor Model (SAM)
- Bezplatný desktopový program, open-source BSD-3-Clause.
- FVE od domácností po utility, baterie Li-ion, olověné, flow batteries, CSP, industrial process heat, wind, marine, solar water heating, fuel cells, geothermal, biomass.
- Detailní bateriové modely napětí, teploty a degradace; finanční modely pro residential/commercial.
- Zdrojový kód lze podle licence použít pro komerční i nekomerční deriváty.
- Zdroje z průzkumu: `turn331426search14`, `turn331426search2`, `turn637305search0`, `turn637305search1`.
- Odkazy:
  - https://sam.nlr.gov/
  - https://github.com/NatLabRockies/SAM

#### 4. HOMER Pro
- Placený komerční nástroj UL Solutions.
- Simuluje hybridní microgrid celý rok s timestep 1 min–1 h, kombinuje stovky/tisíce konfigurací, optimalizuje ekonomiku, sensitivities, outage resilience.
- Některé funkce přes placené add-on moduly.
- Silný vzor pro optimalizaci a ostrovní provoz.
- Zdroje z průzkumu: `turn246689view5`, `turn637305search4`.
- Odkaz: https://homerenergy.com/homer-pro

#### 5. PV*SOL Premium
- Komerční software, německý výrobce.
- 3D střechy, stínění, baterie, EV, vlastní load profiles, worldwide climate data, hodinová/minutová simulace, off-grid.
- Zdroje z průzkumu: `turn536819search8`, `turn536819search20`.
- Odkaz: https://pvsol.software/

#### 6. PVsyst
- Komerční software, PV design, standalone/off-grid, battery storage, weather profiles, komponenty a měření.
- Zdroje z průzkumu: `turn637305search9`, `turn637305search11`.
- Odkaz: https://www.pvsyst.com/

### 7.2 Další open-source a výzkumné frameworky

- **PyPSA** — open-source Python framework pro optimalizaci a simulaci moderních elektrických a propojených energetických systémů, storage, větru, FVE, hydro, sektory. Zdroje `turn274801search5`, `turn692127search6`. https://github.com/PyPSA/PyPSA
- **Calliope** — open-source Apache 2.0, optimalizace energetických systémů od městských čtvrtí po kontinenty, časové a prostorové rozlišení, generic tech models, YAML/CSV. Zdroje `turn637305search5`, `turn692127search5`. https://github.com/calliope-project/calliope
- **oemof** — modulární Python framework pro energetické modelování a optimalizaci, elektřina/teplo/mobilita. Zdroje `turn274801search8`, `turn274801search4`. https://oemof.org/
- **EnergyPLAN** — freeware od Aalborg University, hourly modelování národních/regionálních energetických systémů, elektřina/teplo/chlazení/průmysl/doprava. Zdroje `turn637305search3`, `turn637305search6`. https://energyplan.eu/
- **REopt (National Laboratory of the Rockies / dříve NREL)** — optimalizace mixu FVE, větru, CHP, chilled-water storage, generátorů, geothermal heat pumps, baterií, dispatch a resilience při výpadku. Web tool, API, open-source code. Zdroje `turn536819search1`, `turn536819search2`, `turn536819search4`. https://www.nlr.gov/reopt/
- **QuESt (Sandia National Laboratories)** — open-source Python platforma pro storage analytics; technologie, výkon, behind-the-meter, microgrid, valuation, app hub/workspace; průzkum vyhledávání uváděl QuESt 3.0, otevřená cached stránka měla QuESt 2.0, proto při budoucích aktuálních tvrzeních ověřit verzi. Zdroje `turn637305search12`, `turn246689view2`. https://www.sandia.gov/ess/tools-resources/quest
- **resLoadSIM (European Commission JRC)** — open-source rezidenční load profile simulator, až minutové rozlišení, model domácích spotřebičů, heat demand/TČ, EV, PV, baterie a low-voltage grid. Zdroje `turn274801search6`, `turn692127search4`. https://ses.jrc.ec.europa.eu/resloadsim-about
- **OpenStudio / EnergyPlus** — bezplatný open-source building energy modeling; EnergyPlus a OpenStudio pro model budov, spotřeby, TUV, HVAC, vody. Zdroje `turn274801search2`, `turn331426search7`, `turn331426search41`. https://www.nlr.gov/buildings/openstudio ; https://energyplus.net/
- **Modelica Buildings Library** — open-source library s 3,000+ modely/funkcemi, dynamic models HVAC, TČ, water/ice tanks, boreholes, PCM, batteries, controls, electrical systems. Zdroje `turn274801search0`, `turn246689view3`. https://simulationresearch.lbl.gov/modelica/
- **OpenModelica** — open-source Modelica simulation environment, Windows/Linux/Mac, rovnice, GUI a solver. Zdroje `turn536819search0`, `turn536819search9`. https://openmodelica.org/
- **TRNSYS** — komerční transient system simulation tool, solar, building, HVAC, renewable, cogeneration; extensive component library. Zdroje `turn536819search3`, `turn536819search17`. https://trnsys.org/
- **PV_LIB / pvlib-python** — open-source PV simulation library. Zdroj `turn274801search15`.

### 7.3 Písková a vodní akumulace — důležité specializované projekty

#### Modelica Sand Heating Package
- Open-source Modelica package pro silica sand thermal energy storage v building/district heating.
- Zahrnuje komponenty, subsystems, controls a simulační skripty.
- BSD-3-Clause.
- Zdroje `turn331426search5`, `turn331426search8`, `turn331426search9`.
- GitHub: https://github.com/sbslab/modelica-sand

#### OpenTerrace
- Open-source Python framework pro packed-bed thermal storage simulation.
- Finite Volume Method, transient temperature response, supports varied bed/tank shapes, materials, phase change.
- Zdroje `turn331426search1`, `turn331426search4`.
- Docs: https://openterrace.github.io/openterrace-python/
- GitHub: https://github.com/OpenTerrace/openterrace-python

#### EnergyPlus stratified water tanks
- Multi-node stratified water tank models with vertical conduction, inter-node fluid flow, temperature inversion mixing, detailed energy balance, substeps.
- Zdroje `turn331426search7`, `turn331426search41`.
- https://energyplus.net/

#### Modelica Buildings Library
- Water and ice tanks, boreholes/borefields, PCM, battery models.
- Zdroje `turn274801search0`, `turn246689view3`.

#### GitHub `tomdacu/thermal_battery_simulator`
- Vyhledávací výsledek popisoval 3D sand-battery thermal storage simulator s packed bed, vessel, gas circuit, GUI.
- Nízká evidence vyspělosti; nebyl dosud vyhodnocen.
- Zdroje `turn331426search11`, `turn331426search13`.
- https://github.com/tomdacu/thermal_battery_simulator

### 7.4 Shrnutí konkurenční pozice

- PEGE: velmi přímý konkurent celkovým rozsahem.
- BREOS: velmi přímý konkurent FVE/baterie/ekonomika.
- SAM: důležitý open-source výpočtový základ.
- HOMER: benchmark pro optimalizaci microgridů.
- PV*SOL/PVsyst: specialisté na PV návrh.
- EnergyPlus/Modelica/OpenTerrace/Modelica Sand: fyzikální knihovny pro tepelnou akumulaci.
- Nebyl nalezen přesně totožný hotový, uživatelsky jednoduchý, otevřený a snadno instalovatelný desktopový program, který by v jednom workflow pro domácnosti komplexně integroval elektrické baterie, vodní tepelnou akumulaci, pískovou akumulaci, TČ, FVE, autonomii a ekonomickou optimalizaci. Toto je pouze závěr z provedeného průzkumu, ne důkaz absolutní neexistence.
- Důležitá pozice: „nezávislý otevřený energetický návrhář, který porovnává elektrickou a tepelnou akumulaci v jednom uživatelsky přístupném programu.“
- Nesmí se tvrdit, že projekt je první nebo že nemá konkurenci.

**Poznámka k citacím:** Výše uvedené identifikátory `turn...` jsou interní reference původního webového průzkumu, nikoli trvalé veřejné URL. Další AI má ověřit aktuální stav, verze, licence a funkce přímo u primárních zdrojů před tím, než podle nich učiní rozhodnutí.

---

## 8. Doporučený technický audit open-source základů

Další doporučený krok po konkurenčním průzkumu:

**Technický audit pěti open-source základů: SAM, BREOS, EnergyPlus, Modelica Sand a OpenTerrace.**

Audit má porovnat:
- licence a kompatibilitu s plánovaným open-source projektem;
- skutečné výpočtové modely, vstupní a výstupní parametry;
- přesnost, validační data a limity;
- možnosti integrace do Python backendu;
- možnosti Windows distribuce bez Pythonu;
- zda integrovat knihovnu, převzít pouze metodiku, nebo vyvinout vlastní model;
- doporučit konkrétní architekturu a promítnout ji do GitHub roadmapy.

Nepřepisovat či neintegrovat bez kontroly kompatibility licencí. Zvláštní pozornost věnovat GPL-3.0 OpenTerrace a BSD-3-Clause u SAM/Modelica Sand/BREOS; licence a závislosti ověřit v aktuálním zdrojovém kódu a release.

---

## 9. Doporučené další kroky — prioritizovaný backlog

1. Pollnout CI pro PR #1 na aktuálním head SHA `2c142a8f1db5ea6d069b302413a5dc105340c4d0`, protože aktuální status není znám.
2. Projít celý repo tree a odstranit případné zbylé zmínky o vodíku.
3. Důkladně zkontrolovat `eso/advanced_storage.py`, `eso/system.py`, tests a API kompatibilitu. Ověřit, že `BatterySpec.validate()` existuje a že parametry sedí na původní dataclass.
4. Provést audit SAM/BREOS/EnergyPlus/Modelica Sand/OpenTerrace.
5. Zlepšit model vodní nádrže na víceuzlový stratifikovaný.
6. Zlepšit model písku z lumped modelu na prostorový/packed-bed model s teplotními gradienty a tepelnými ztrátami.
7. Doplnit real-world load/weather profiles, pvlib/PVGIS, bateriové aging, multi-year off-grid.
8. Propojit Storage Laboratory s hlavním projektovým workflow.
9. Pak vytvořit PySide6 desktop GUI a Windows installer.
10. Až po stabilní verzi 1.0 řešit marketing a monetizaci.

### 9.1 Detailnější doporučení pro modely

**Vodní nádrž:**
- víceuzlová stratifikovaná nádrž;
- vertikální vedení tepla;
- vstupní/výstupní průtoky;
- míchání při teplotní inverzi;
- výměník a teplotní spád;
- potrubní a cirkulační ztráty;
- různé zdroje tepla (odporové topné těleso, TČ, solární termika, kotel);
- sanitární TUV odlišit od topné akumulační vody;
- hygienická ochrana a bezpečnostní limity jako samostatná vrstva.

**Písek:**
- packed-bed nebo jiná explicitní geometrie;
- více prostorových uzlů / finite-volume;
- teplotní gradienty;
- tepelné ztráty přes plášť, dno, víko a tepelné mosty;
- přenos tepla mezi médiem a zásobníkem;
- nabíjecí/vybíjecí výkon a účinnost;
- životnost a tepelné cyklování;
- jasné rozlišení mezi uloženým teplem a případnou konverzí zpět na elektřinu.

**Baterie:**
- jasně definovat chemii, kapacitu, výkon, účinnost, SOC limity;
- degradace cyklická a kalendářní;
- teplota a výkonové limity;
- konkrétní modely zařízení až při dostupných datech výrobce;
- nepovažovat obecnou chemickou předvolbu za garanci reálného produktu.

**Off-grid:**
- hodinová nebo jemnější chronologie;
- víceleté počasí a zatížení;
- sezónnost;
- kritické a nekritické zátěže;
- load shedding;
- výpadky sítě 3/7/14/30 dní;
- palivové zásoby a spotřeba, pokud je zdroj na palivo;
- SOC a výkonové limity;
- extrémní scénáře a citlivost;
- výsledky včetně neuspokojené energie a doby autonomie.

---

## 10. Architektura a produktové směřování

Dlouhodobý cíl je oddělit výpočtové jádro od GUI:
- výpočtové jádro v Pythonu s jasným API a jednotkovými testy;
- vstupní model projektu jako verzovatelná datová struktura;
- oddělené modely výroby, elektrických úložišť, tepelných úložišť, spotřeb, počasí, sítí a automatizace;
- časový dispatch/optimalizace nad společnou časovou osou;
- výsledková vrstva pro ekonomiku, technické metriky a report;
- desktopové GUI (zvažováno PySide6);
- samostatná distribuce pro Windows bez nutnosti instalovat Python;
- možnost lokálního/offline běhu.

Nedělat z UI místo, kde jsou ukryté fyzikální výpočty. Výpočtové modely mají být testovatelné samostatně a GUI má být klientem API.

Udržovat transparentnost: uživatel musí vidět, jaké předpoklady, profily, zdroje dat, účinnosti, limity a ceny vedly k výsledku. Umožnit ruční přepsání automaticky navržených parametrů.

---

## 11. Distribuce a případná monetizace

Produkt má zůstat bezplatný a open-source. Možné doplňkové příjmy:
- dobrovolné příspěvky;
- sponzoring;
- placená podpora;
- zakázkové úpravy;
- integrace a školení.

Monetizace nesmí vést k tomu, že základní funkce nebo možnost použití programu budou uměle uzamčeny. Nejprve dosáhnout stabilní verze 1.0, až poté řešit marketing a monetizaci.

Windows instalátor zatím neexistuje. Cílem je hotová samostatná aplikace bez instalace Pythonu a složitých závislostí.

---

## 12. Pravidla pro další AI asistenty a přispěvatele

1. Před zahájením práce si načti tento soubor a související dokumentaci v `docs/`.
2. Rozlišuj fakta o aktuálním kódu, záměr produktu, plán a hypotézu. Neříkej, že je funkce hotová, dokud ji neověříš v repozitáři a testech.
3. Neprováděj změny na `main`. Pracuj na existující vývojové větvi nebo na nové větvi od aktuálního head podle konkrétního zadání.
4. Neprováděj merge PR bez výslovného souhlasu uživatele.
5. Nikdy znovu nepřidávej vodík do rozsahu projektu, dokud uživatel výslovně nezmění toto rozhodnutí.
6. Nezaměňuj roční bilanci za hodinovou autonomii.
7. Nevydávej zjednodušené screeningové modely za certifikovaný návrh nebo validovaný fyzikální model.
8. U každé nové fyzikální funkce přidej jednotky, dokumentované předpoklady, validaci vstupů a testy.
9. U každé externí knihovny ověř aktuální licenci, závislosti, aktivitu projektu, kompatibilitu s Windows a možnosti redistribuce. Nepředpokládej kompatibilitu jen podle názvu licence.
10. U každého CI tvrzení zkontroluj běh vztahující se přesně k aktuálnímu commit SHA.
11. Při změnách aktualizuj README, relevantní docs a roadmapu.
12. Výstupní aplikace má být použitelná běžným uživatelem bez programování a bez ruční instalace Pythonu.
13. Preferuj ověřené primární zdroje a u nejistých údajů jasně uveď nejistotu.
14. Nepoužívej falešná data o počasí, cenách, účinnostech ani dostupnosti zařízení. Pokud nejsou k dispozici, označ vstup jako uživatelský předpoklad.
15. Před větší změnou nejprve zkontroluj existující implementaci a testy, abys neduplikoval již hotovou práci.

---

## 13. Rychlý stavový přehled k 2026-12-04

| Oblast | Stav |
|---|---|
| Python package `eso` | Existuje |
| Streamlit aplikace | Existuje |
| Základní roční screening | Existuje, zjednodušený |
| Chemické předvolby baterií | Implementovány screeningově |
| Písková tepelná akumulace | Implementována zjednodušeně |
| Vodní tepelná nádrž | Implementována jednouzlově |
| Integrovaný hodinový dispatch | Implementován v základní experimentální podobě |
| Časová dostupnost sítě | Implementována |
| Kandidátní prohledávání kapacit | Implementováno, není globální solver |
| Storage Laboratory UI | Samostatná Streamlit stránka |
| Integrace do hlavního workflow | Nedokončena |
| Stratifikovaná vodní nádrž | Není hotová |
| Prostorový packed-bed model písku | Není hotový |
| PVGIS/pvlib a lokální počasí | Není hotové |
| Multi-year off-grid validace | Není hotová |
| Plnohodnotná ekonomická optimalizace | Není hotová |
| PLC deployment | Není hotový |
| PySide6 desktop GUI | Není hotové |
| Samostatný Windows instalátor | Není hotový |
| CI pro head SHA `2c142a8f1db5ea6d069b302413a5dc105340c4d0` | Při poslední kontrole neověřeno |
| PR #1 | Open, draft, nemerged |
| Vodík | Výslovně vyloučen |

---

**Konec předávacího dokumentu.** Tento soubor je živý projektový kontext. Při zásadní změně architektury, stavu implementace, CI nebo rozhodnutí vlastníka jej aktualizujte a uveďte datum a commit.


---

## 14. Current technical integration strategy (approved 2026-12-05)

The owner approved a specialist-engine-first strategy. Do not independently reimplement all physics models before auditing existing engines.

Canonical plan: [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).

Order:
1. Audit SAM/PySAM and BREOS for PV and batteries.
2. Audit EnergyPlus and Modelica Buildings for stratified hot-water tanks.
3. Audit Modelica Sand and OpenTerrace for sand/packed-bed thermal storage.
4. Benchmark current ESO models against specialist engines using identical frozen inputs and explicit units/time steps.
5. Select components and define ESO-owned normalized adapter inputs/outputs.
6. Build the ESO system optimizer and UI above the adapters.

Initial findings recorded in the plan:
- SAM source and BREOS declare BSD-3-Clause; Modelica Buildings and Modelica Sand are also BSD-3-Clause.
- EnergyPlus uses a BSD-like license with additional attribution/name-use terms that must be preserved and reviewed.
- BREOS current development metadata requires Python >=3.11.5, while ESO currently declares >=3.10; do not silently change the minimum runtime.
- OpenTerrace has a material license conflict: upstream main LICENSE.txt contains GPL-3.0 text while pyproject.toml and PyPI metadata declare MIT. It is blocked from integration until the rights holder clarifies the authoritative license for a pinned revision and upstream metadata/files are reconciled.
- No candidate is yet approved for production integration. Do not add all engines as mandatory dependencies.
- Benchmark thresholds must be set before each run, based on model scope, solver tolerances and uncertainty; do not tune thresholds after seeing results.
- Keep existing ESO models as baseline/fallback until reference comparisons and adapter proof-of-concepts pass.
- Never add hydrogen to the project.

At the time of this update, this is a documented strategy and initial source audit only. No engine has yet been installed, run, numerically benchmarked or integrated. Do not claim otherwise.


### 14.1 Technical integration audit progress (2026-12-05)

The owner approved a specialist-engine-first integration plan. The canonical and detailed plan is [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md). It contains:
- immutable audit snapshot SHAs for SAM, BREOS, EnergyPlus, Modelica Buildings, Modelica Sand and OpenTerrace;
- license/runtime constraints;
- detailed benchmark cases for PV, battery, hot-water tanks and sand packed beds;
- normalized adapter contract proposal;
- work packages and acceptance gates;
- deeper source inspection findings.

Additional source-level conclusions:
- BREOS has public Python exports for PV, battery, degradation, economics and optimization, but its `App` facade expects location/PV/load configuration and may invoke its own weather/load/economic assumptions. Prove an in-memory fixed-series path before selecting it.
- SAM supports detailed PV-battery, simplified PVWatts-battery, custom-generation-profile battery and standalone battery modes. Explicitly match AC/DC topology and energy measurement boundary. Do not use remote REopt dispatch for offline operation.
- Modelica Sand is a high-temperature particle-storage plant package (nominal example sand temperature around 1,200 °C) with conveyors, heater controls, heat exchangers and a stratified tank. It is not automatically a model of a low-temperature stationary sand tank.
- OpenTerrace uses finite-volume transient packed-bed modelling, including 1-D cylindrical domains and user-defined bed material properties. It may be physically relevant to a packed-bed sand store, but it remains blocked by the GPL-3.0 LICENSE.txt versus MIT pyproject conflict.
- EnergyPlus and Modelica Buildings are both strong candidates for a stratified hot-water tank reference. The first implementation comparison should include headless EnergyPlus vs a Modelica FMU workflow.

Tracking issue: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/issues/2

**Progress truth:** source metadata and source files have been inspected and audit commits pinned. No external candidate has yet been installed, executed, benchmarked numerically or integrated. Do not claim that a benchmark or Windows packaging test has passed.


### 14.2 CI correction during the integration work (2026-12-05)

A CI run for commit `16c793e02d9b0493fe7a027bceca063e303d31e1` confirmed 18 tests passed but Ruff failed on `PERF102` in `app/pages/1_Storage_Laboratory.py`. The loop was corrected to iterate over `CHEMISTRY_PRESETS.values()`.

The subsequent code commit `13d817fa26bd519cf0b2f7cad841dd47d2f15445` has a verified successful CI run: tests passed and Ruff lint passed. The technical integration plan was then extended in documentation-only commit `f91ee135eb733cf0c842020e49ce6a43d3df461f`. Check the exact current branch head's CI before any merge or release; do not infer CI success for a later commit from the prior code commit.

Additional source-level audit notes are in the canonical integration plan:
- BREOS battery defaults to DC coupling; the ESO current abstraction is AC-side. Benchmarks must explicitly align coupling topology and inverter boundaries.
- OpenTerrace's pinned `Phase.select_h_coeff` appears to reference undefined `correlation` rather than its `h_exp` parameter. This is only a static suspicion and needs a minimal runtime reproduction if licensing is resolved.


### 14.3 First executable specialist-engine POC (2026-12-05)

A separate optional NLR PySAM battery smoke test was committed:
- `integrations/sam/battery_smoke.py`
- `integrations/sam/requirements.txt` pins `NLR-PySAM==8.0.0`
- `integrations/sam/README.md`
- `.github/workflows/sam-poc.yml` runs on Windows x64 / CPython 3.11

The script uses SSC Battery with `CustomGenerationBatterySingleOwner`, a deterministic 8,760-step generation/custom-dispatch profile, and checks finite SOC output. It does not use a remote weather service. PySAM is optional and is not a core dependency.

Updated compatibility fact: PySAM 8.0.0 documents CPython 3.9–3.14 and Windows 10 x64 support, so it does not force ESO's Python >=3.10 minimum to change. Install name is `NLR-PySAM`, import namespace is `PySAM`.

**Status:** POC files are committed, but do not claim the Windows workflow passed until Actions reports success. Even a successful smoke test only proves execution/packaging; it is not yet a numerical comparison against ESO. Next: capture SAM's actual battery parameters/outputs, match them to ESO BatterySpec and run identical time-series tests.

Canonical details and sources: [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).


External independent review briefs for Grok and Claude are now available in [EXTERNAL_AI_REVIEW_TASKS.md](EXTERNAL_AI_REVIEW_TASKS.md). Grok is assigned the PV/battery SAM-PySAM/BREOS audit; Claude is assigned the thermal-engine, architecture and licensing audit. These are optional independent reviews and do not block implementation.


### 14.4 First PySAM Windows smoke test passed (2026-12-05)

Initial workflow run succeeded: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47448895847
- Windows Server 2025 x64, CPython 3.11.9
- NLR-PySAM 8.0.0 installed and SSC Battery executed.
- 8,760 SOC samples returned; SOC 15.0567–55.0172%; average round-trip efficiency 94.5673%; maximum reported cycles 364.

Caveat: the first script output labels mistakenly used `_fraction`; official PySAM docs specify SOC and round-trip efficiency in percent. The follow-up script corrects field names and captures model parameters. Its workflow is separate and must pass before the parameter export is relied upon.

Detailed report: [integrations/sam/POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

This proves optional native PySAM execution on a Windows runner only. It is not a numerical benchmark against ESO and does not establish a general battery efficiency. Next gate: align SAM battery capacity, AC/DC coupling, power limits, efficiencies, SOC bounds, initial SOC and timestep with ESO BatterySpec and compare identical time-series cases.


Important PySAM POC correction: the first successful smoke run used `CustomGenerationBatterySingleOwner` and exported a 240 MWh / ~62.5 MW charge / ~57.6 MW discharge default — utility scale, not household scale. The script has been changed to `CustomGenerationBatteryResidential` with kW-scale profiles and guardrails (<=100 kWh, <=50 kW). The follow-up Windows workflow must pass and its actual parameters be inspected before any household benchmark. The first run remains only an engine-execution proof.


Residential PySAM run now passed on Windows Server 2025 x64 / CPython 3.11.9 with NLR-PySAM 8.0.0: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449235918. The selected `CustomGenerationBatteryResidential` default reports 12.4564 kWh, 5.19017 kW AC charge, 4.78326 kW AC discharge, AC-connected Li-ion, SOC 30–95%, initial SOC 50%, average RTE 93.1349%, and 8,760 SOC samples. This is an execution baseline, not yet a comparison with ESO. See [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

Next: build an identical hourly PV/load fixture for SAM and ESO, explicitly map AC coupling and parameters, compute SOC/energy deviations, and label any use of symmetric efficiency derived from average RTE as an approximation rather than independent validation.


A first SAM-vs-ESO battery trajectory diagnostic is now implemented in `integrations/sam/compare_eso_battery.py` and wired into the Windows optional-engine workflow. It uses identical hourly PV/load inputs and maps SAM's average RTE to a symmetric one-way ESO efficiency. This is intentionally a calibrated diagnostic, not independent validation or a pass/fail engine-selection gate. The first run of this comparison is pending; see [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).


Important PySAM 8.0.0 dispatch-mode correction: `batt_custom_dispatch` requires `batt_dispatch_choice=2` (InputBatteryPower), while choice 3 is ManualDispatch and uses `dispatch_manual_*` fields. Earlier POC scripts set choice 3, so their SOC/RTE results are not valid for the intended prescribed custom dispatch. The first large SOC deviation (42.02 percentage points) is invalid as a model comparison and must not be interpreted as ESO model error. Both scripts are corrected to choice 2; smoke test now asserts both charge and discharge SOC movement. Await the corrected Windows workflow before using any SOC/RTE diagnostic results. See [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).


Corrected PySAM 8.0.0 custom-dispatch workflow passed: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449579586. It now uses `batt_dispatch_choice=2` (InputBatteryPower), which is required for `batt_custom_dispatch`. On the 12.4564 kWh residential case, diagnostic SAM-vs-ESO SOC metrics were MAE 0.69193 pp, RMSE 1.06269 pp, max deviation 3.27052 pp. This is calibrated only: ESO's one-way efficiency was derived from SAM's own average RTE (91.7993%), so it is not independent validation. The earlier 42.02 pp comparison using choice 3 was invalid and withdrawn. Full details: [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

Next: independent battery efficiency inputs/product data, multiple C-rates/SOC windows/temperatures and energy-flow balance checks before any engine selection.


The expanded SAM-vs-ESO diagnostic also captured flow outputs: SAM charge 1,457.7505 kWh, discharge 1,338.2048 kWh, battery loss 119.5457 kWh; AC battery power −0.99904 to +1.00000 kW. ESO totals were charge 1,460.0 kWh and discharge 1,342.6568 kWh. This confirms charge/discharge direction under the corrected choice=2 dispatch. The reported average conversion efficiency equalled average RTE (91.7993%) in this run; do not treat it as a separate one-way efficiency without verifying SSC definitions. Full report: [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).


A PVWatts V8 smoke-test script has now been added at `integrations/sam/pvwatts_smoke.py` and wired into the optional Windows workflow. It uses an in-memory deterministic 8,760-hour synthetic weather profile, explicit 5 kW DC fixed-roof design inputs, and checks hourly AC/DC outputs. This is only an execution/API test; synthetic weather is not a real yield dataset. Its workflow is pending. A real PV benchmark still needs pinned TMY/EPW or measured weather inputs supplied identically to SAM and ESO.


PVWatts V8 Windows smoke test passed: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449950924. NLR-PySAM 8.0.0 on Windows Server 2025 x64 / CPython 3.11.9 accepted a synthetic in-memory 8,760-hour weather dictionary and returned finite hourly AC/DC outputs. The hourly AC sum (4,369.3914 kWh) matched annual AC output exactly. This synthetic weather is only for execution/API plumbing and is not a real yield estimate. Next PV gate: pinned real TMY/EPW or measured weather and identical hourly comparison against ESO. Details: [PVWATTS_POC_RESULTS.md](../integrations/sam/PVWATTS_POC_RESULTS.md).


---

## 12. Aktuální stav integrace výpočtových knihoven — 2026-12-05

### 12.1 Nové soubory v repozitáři

- `docs/ENGINE_INTEGRATION_AUDIT_2026-12-05.md` — předběžný audit licencí, fyzikálních modelů a integrační vhodnosti.
- `docs/BREOS_POC_RESULTS_2026-12-05.md` — výsledky BREOS Windows POC a limity.
- `integrations/breos/breos_smoke.py` — offline smoke test BREOS PV + DC/AC baterie.
- `integrations/breos/requirements.txt` — připnutá volitelná závislost `breos==0.8.1`.
- `.github/workflows/breos-poc.yml` — samostatný Windows workflow.

### 12.2 BREOS 0.8.1 — ověřený stav

- BREOS v0.8.1 vyžaduje Python >=3.11.5; ESO zatím deklaruje Python >=3.10. BREOS proto musí zůstat volitelný/izolovaný, dokud nebude vyřešena strategie distribuce.
- Licence BREOS je BSD-3-Clause.
- Podporuje DC-coupled baterii (default) i AC-coupled baterii přes `battery_coupling = "ac"` a samostatný battery inverter.
- Native battery degradation je field-calibrated pro LFP; BLAST modely mají vlastní chemické modely a je nutné je vyhodnotit odděleně.
- Windows Server 2025 x64 / Python 3.11.9 / BREOS 0.8.1: API smoke test PASS.
- 168 hodin syntetických dat, nikoli reálný výnos:
  - DC: 70.8631 kWh vstup do baterie na DC straně, 63.0604 kWh dodáno z baterie do AC zátěže, absolutní SOC 10–90 %, konec 24.4429 %.
  - AC: 73.9842 kWh vstup do baterie na AC straně, 63.3617 kWh dodáno z baterie do AC zátěže, absolutní SOC 10–90 %, konec 24.5386 %.
- Nabíjecí vstupy jsou na rozdílných elektrických hranicích, takže jejich kWh nelze přímo porovnávat.
- PV DC a PV inverter energy balance assertions prošly s rezidui přibližně 10^-10 Wh až 10^-12 Wh. To ověřuje účetní identitu tohoto testovacího ledgeru, nikoli fyzikální přesnost vůči měření.
- Výstup syntetického počasí není výnosový odhad pro Prostějov ani jinou lokalitu.

### 12.3 SAM / PySAM 8.0.0

- PySAM 8.0.0 běží na Windows Server 2025 x64 / Python 3.11.9.
- Corrected battery dispatch uses `batt_dispatch_choice=2` (InputBatteryPower) with `batt_custom_dispatch`.
- Choice 3 is ManualDispatch and uses `dispatch_manual_*`; older comparison using choice 3 was invalid and withdrawn.
- Residential SAM battery smoke, PVWatts V8 synthetic weather smoke and SAM-vs-ESO battery diagnostic passed in earlier runs.
- Battery SOC diagnostic is calibrated using SAM's own reported average RTE; it is not independent validation.
- PVWatts smoke uses synthetic weather and is not a real location yield.

### 12.4 Licence and compatibility blockers

- OpenTerrace upstream `LICENSE.txt` contains GPL-3.0, while upstream `pyproject.toml` and PyPI metadata declare MIT. This is a material unresolved conflict. Do not bundle/integrate until the maintainers clarify the authoritative licence for a pinned commit/release in writing and correct the repository.
- Modelica Sand Heating Package declares BSD-3-Clause but references Modelica Buildings Library 9.0.0. Compatibility with current Buildings 14.0.0/OpenModelica must be tested.
- Modelica Buildings Library 14.0.0 declares BSD-3-Clause and is a strong candidate for dynamic thermal storage, but Windows deployment needs a Modelica compiler/solver or FMU runtime strategy.
- EnergyPlus has a mature multi-node stratified water tank model; treat it as a reference engine or optional building-level adapter, not automatically a lightweight tank library.

### 12.5 Next engineering steps

1. Build a pinned real-weather PV benchmark (TMY/EPW or measured data) and feed exactly the same hourly weather, units, timezone, timestamp basis, orientation, module/inverter parameters and losses to SAM and BREOS.
2. Compare per-step PV DC/AC flows and energy balance, not only annual kWh. Clearly document differences between PVWatts and BREOS/pvlib model assumptions.
3. Build independent battery comparison cases using product-derived efficiencies, more than one C-rate, SOC window and temperature. Compare flows, energy balance and SOC, not a calibrated RTE-only score.
4. Create an EnergyPlus stratified hot-water tank reference case and compare it with ESO's one-node model under identical boundary conditions.
5. Prototype a Modelica Buildings water-tank FMU; record solver, FMU standard, binary dependencies, runtime and Windows packaging impact.
6. Test Modelica Sand against its declared Buildings 9.0.0 dependency and current toolchain.
7. Only after these tests define the unified adapter API and optimizer integration. Keep optional heavy engines out of the core installation.
8. Keep OpenTerrace blocked pending written licence clarification.
9. Never add hydrogen to this project unless the owner explicitly reverses the decision.


---

## 14. Aktualizace stavu po 2026-12-05 — BREOS a externí review

### Aktuální ověřený branch head
- Branch: `feat/multi-technology-storage-core`
- Head před přidáním tohoto záznamu: `f58b597b90b996f4c22ea07a647a83372ec92c8b`
- PR #1: open, draft, nemerged; `main` zůstává nedotčen.
- Na uvedeném headu byly ověřeny jako **PASS**:
  - PR CI: run `47452072158`
  - Optional BREOS smoke: run `47452072199`
  - Optional SAM/PySAM smoke: run `47452072371`
  - Push CI: run `47452065804`
- Tyto výsledky jsou důkazem úspěšného běhu testů a smoke workflow, nikoli nezávislé fyzikální validace. Po každé další změně se musí znovu ověřit CI pro nový head.

### Externí nezávislé review
Přidán samostatný soubor `docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md`. Obsahuje jednu ucelenou otázku pro Claude: kriticky posoudit celý technický plán, výběr enginů, fyzikální benchmarky, integrační architekturu, licence a Windows distribuci a navrhnout nejkratší bezpečnou roadmapu. Claude nebyl tímto krokem osloven; soubor je připraven ke zkopírování.

### Další prioritní práce
1. Získat a archivovat skutečný hodinový TMY dataset PVGIS pro referenční lokalitu Prostějov; uložit přesnou polohu, datum stažení, databázi, verzi API, vybrané roky po měsících, časový offset, jednotky a SHA-256 souboru.
2. Vytvořit normalizovaný, verzovaný weather fixture, který bude dodán identicky do SAM/PySAM a BREOS. Nepoužívat živé API při testu; benchmark musí být offline a reprodukovatelný.
3. Nejprve ověřit samotnou PV výrobu bez baterie. Porovnat hodinové DC/AC toky a roční energii; nepovažovat rozdíl mezi odlišnými fyzikálními modely za chybu bez analýzy jejich předpokladů.
4. Až poté přidat samostatný předepsaný bateriový dispatch a sjednotit elektrické hranice AC/DC.
5. Teprve po PV/battery benchmarku pokračovat EnergyPlus stratifikovanou vodní nádrží a Modelica Buildings FMU.

PVGIS 6 je k datu tohoto záznamu publikován jako beta 6.0.2. TMY API má novější schéma a explicitní irradiance time offset; před fixture je nutné zaznamenat přesné schéma a uložit surovou odpověď. TMY je typický syntetický rok složený z vybraných měsíců, nikoli konkrétní historický rok ani garance skutečného počasí.



========================================================================================
FILE: docs/ENGINE_INTEGRATION_AUDIT_2026-12-05.md
========================================================================================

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



========================================================================================
FILE: integrations/sam/POC_RESULTS.md
========================================================================================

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



========================================================================================
FILE: integrations/sam/PVWATTS_POC_RESULTS.md
========================================================================================

# PVWatts V8 smoke-test result

**Date:** 2026-12-05  
**Workflow:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449950924  
**Job ID:** `145448883580`  
**Code snapshot:** `d6ed540f671208069a14fce014fb3430d9c2f80b`  
**Runner:** Windows Server 2025 x64  
**Python:** CPython 3.11.9 x64  
**Package:** NLR-PySAM 8.0.0  
**Result:** PASS — PVWatts V8 executed and returned 8,760 finite hourly AC/DC values.

## Inputs

- Configuration: `PVWattsNone`
- System DC nameplate: 5.0 kW
- Array: fixed roof mount
- Tilt: 35°
- Azimuth: 180° (south)
- System losses: 14%
- DC/AC ratio: 1.2
- Inverter efficiency: 96%
- Weather: deterministic synthetic 8,760-hour in-memory profile
- Metadata: latitude 49.5°, longitude 17.1°, UTC offset +1, elevation 250 m

The weather dictionary included timestamp arrays plus DNI, DHI, GHI, dry-bulb temperature and wind speed. No external weather API or weather file was used.

## Outputs

| Metric | Value | Unit |
|---|---:|---|
| Hourly samples | 8,760 | hours |
| Annual AC energy | 4,369.3914 | kWh |
| Sum of hourly AC output | 4,369.3914 | kWh |
| Difference (hourly sum − annual output) | 0.0000 | kWh |
| Peak AC power | 3,701.195 | W |
| Peak DC power | 3,857.707 | W |

## Interpretation

This proves:
- PySAM's PVWatts V8 module installs and runs on the tested Windows x64 environment.
- The module accepts an in-memory hourly weather dictionary, including timestamps and weather series.
- Hourly AC output integrates exactly to the module's annual AC output for this case.

It does **not** prove:
- the synthetic profile represents real climate at the stated coordinates;
- the 4,369 kWh output is a valid yield estimate for Prostějov or any other location;
- PVWatts matches ESO or measured PV production;
- a user-facing Windows 10/11 packaged application is ready.

Do not use the synthetic result for system sizing, yield estimates or financial calculations.

## Next gate

Pin a real TMY/EPW or measured hourly weather series, preserve its provenance and timezone, and pass the exact same weather, array orientation, module/system parameters and losses to SAM and the ESO PV model. Compare hourly DC/AC power and integrated annual energy before choosing a production PV adapter.



========================================================================================
FILE: docs/BREOS_POC_RESULTS_2026-12-05.md
========================================================================================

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



========================================================================================
FILE: docs/STORAGE_MODELS.md
========================================================================================

# Storage and integrated simulation models

## Electrical batteries
LFP, NMC and Li-polymer screening presets are provided. They are illustrative only.
Li-polymer describes cell construction and does not uniquely identify cathode
chemistry. Replace values with manufacturer data for usable SOC, AC efficiency,
power, temperature, ageing and warranty conditions.

## Sand thermal storage
The model calculates sensible heat (mass times specific heat times temperature
swing), cylindrical sand volume and diameter for a selected height, surface area
and first-order standing loss (U*A*temperature difference). It does not resolve
temperature gradients, void fraction, thermal bridges, refractory design, heat
exchanger pinch points or vessel engineering. Vessel size must include insulation,
freeboard and shell beyond the sand volume.

## Hot-water thermal storage
The water-tank model sizes water mass and volume from required useful heat and
temperature swing using water density and specific heat. It supports a single-node
temperature state, heater input power, heat-exchanger output power and first-order
standing losses. In the integrated dispatch model, the tank is represented by
usable thermal capacity, charge/discharge power and a daily fractional heat loss.
The detailed tank model is a separate API and exposes temperature per timestep.

The current models do not resolve stratification, mixing, pipe losses, recirculation,
coil approach temperatures, flow rates, pressure, expansion vessel sizing, water
quality, Legionella control strategy or scald protection. Real installations need
manufacturer data and qualified hydraulic/safety design. Electrical heater input
(kWh_e) and stored useful heat (kWh_th) are reported separately.

## Integrated dispatch and optimization
The integrated engine couples PV, electric load, battery, optional sand and hot-water
thermal stores, heat demand and grid. The first dispatch policy is deterministic.
The sizing search ranks finite candidate combinations by illustrative CAPEX plus
unserved-load penalties; it is not a global optimizer or lifecycle financial model.
Tariffs, export revenue, replacement cashflows, discounting, degradation and
multi-year weather uncertainty remain future work.

Electrical energy/power use kWh/kW; useful thermal energy/power use kWh_th/kW_th.
Do not treat kWh_th and kWh_e as interchangeable. Outputs are preliminary screening
results, not certified equipment or safety designs.



========================================================================================
FILE: pyproject.toml
========================================================================================

[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "energy-system-optimizer-pro"
version = "0.1.0"
description = "Vendor-neutral energy system configurator and preliminary optimizer"
readme = "README.md"
requires-python = ">=3.10"
license = {text = "MIT"}
authors = [{name = "Energy System Optimizer Pro contributors"}]
dependencies = ["streamlit>=1.35"]

[project.optional-dependencies]
dev = ["pytest>=8.0", "ruff>=0.5"]

[tool.setuptools.packages.find]
where = ["."]
include = ["eso*"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py310"



========================================================================================
FILE: eso/advanced_storage.py
========================================================================================

"""Extended storage models: battery chemistry, sand and hot-water thermal storage."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, pi


@dataclass(frozen=True)
class ChemistryPreset:
    name: str
    round_trip_efficiency: float
    min_soc: float
    max_soc: float
    indicative_cycle_life: int
    indicative_calendar_life_years: float
    note: str

CHEMISTRY_PRESETS = {
 "LFP": ChemistryPreset("LFP", .94, .10, .95, 6000, 15, "Illustrative stationary LFP values; replace with product data."),
 "NMC": ChemistryPreset("NMC", .93, .10, .90, 3000, 12, "Illustrative NMC values; product and operating window dominate."),
 "LI_POLYMER": ChemistryPreset("Li-polymer", .92, .10, .90, 1500, 8, "Polymer is cell construction, not a unique chemistry."),
}
def chemistry_preset(name: str) -> ChemistryPreset:
    key=name.upper().replace("-","_")
    if key not in CHEMISTRY_PRESETS: raise ValueError(f"Unknown chemistry: {name}")
    return CHEMISTRY_PRESETS[key]

@dataclass(frozen=True)
class SandGeometry:
    mass_kg: float
    density_kg_m3: float
    specific_heat_kj_kg_k: float
    usable_delta_temperature_k: float
    cylinder_diameter_m: float
    cylinder_height_m: float
    insulation_u_value_w_m2_k: float
    ambient_temperature_c: float
    mean_storage_temperature_c: float
    @property
    def volume_m3(self): return self.mass_kg/self.density_kg_m3
    @property
    def thermal_capacity_kwh(self): return self.mass_kg*self.specific_heat_kj_kg_k*self.usable_delta_temperature_k/3600
    @property
    def external_area_m2(self):
        r=self.cylinder_diameter_m/2
        return 2*pi*r*self.cylinder_height_m+2*pi*r*r
    @property
    def estimated_standing_loss_kw(self):
        return self.insulation_u_value_w_m2_k*self.external_area_m2*max(0,self.mean_storage_temperature_c-self.ambient_temperature_c)/1000
    def validate(self):
        positive = (
            "mass_kg", "density_kg_m3", "specific_heat_kj_kg_k",
            "usable_delta_temperature_k", "cylinder_diameter_m", "cylinder_height_m",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in (
            "insulation_u_value_w_m2_k", "ambient_temperature_c",
            "mean_storage_temperature_c",
        ):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if (
            self.insulation_u_value_w_m2_k < 0
            or self.mean_storage_temperature_c < self.ambient_temperature_c
        ):
            raise ValueError("Invalid insulation or temperature")

@dataclass(frozen=True)
class SandSizingResult:
    mass_kg: float
    volume_m3: float
    cylinder_diameter_m: float
    cylinder_height_m: float
    ideal_capacity_kwh_th: float

def size_sand_geometry(required_kwh_th: float, *, density_kg_m3=1600, specific_heat_kj_kg_k=.84, delta_temperature_k=500, cylinder_height_m=3):
    vals=(required_kwh_th,density_kg_m3,specific_heat_kj_kg_k,delta_temperature_k,cylinder_height_m)
    if any(not isfinite(x) or x<0 for x in vals) or any(x==0 for x in vals[1:]): raise ValueError("Invalid sand sizing input")
    mass=required_kwh_th*3600/(specific_heat_kj_kg_k*delta_temperature_k)
    volume=mass/density_kg_m3
    diameter=(4*volume/(pi*cylinder_height_m))**.5 if volume else 0
    return SandSizingResult(mass,volume,diameter,cylinder_height_m,required_kwh_th)


def battery_spec_for_chemistry(capacity_kwh: float, max_charge_kw: float,
                               max_discharge_kw: float, chemistry: str,
                               *, initial_soc: float = 0.5):
    """Build the common dispatch spec from an explicitly illustrative chemistry preset."""
    from math import sqrt

    from .storage import BatterySpec
    preset = chemistry_preset(chemistry)
    one_way = sqrt(preset.round_trip_efficiency)
    return BatterySpec(
        capacity_kwh=capacity_kwh,
        max_charge_kw=max_charge_kw,
        max_discharge_kw=max_discharge_kw,
        charge_efficiency=one_way,
        discharge_efficiency=one_way,
        min_soc=preset.min_soc,
        max_soc=preset.max_soc,
        initial_soc=initial_soc,
        chemistry=preset.name,
    )


def estimate_battery_life_years(annual_discharge_kwh: float,
                                nominal_capacity_kwh: float,
                                chemistry: str) -> float:
    """Screening life estimate from equivalent full cycles and calendar-life cap.

    Assumes annual discharged energy is measured at the battery DC side and
    ignores temperature, C-rate, depth-of-discharge distribution and ageing
    acceleration. It is not a warranty prediction.
    """
    if not isfinite(annual_discharge_kwh) or annual_discharge_kwh < 0:
        raise ValueError("annual_discharge_kwh must be finite and >= 0")
    if not isfinite(nominal_capacity_kwh) or nominal_capacity_kwh <= 0:
        raise ValueError("nominal_capacity_kwh must be finite and > 0")
    preset = chemistry_preset(chemistry)
    if annual_discharge_kwh == 0:
        return preset.indicative_calendar_life_years
    equivalent_full_cycles_per_year = annual_discharge_kwh / nominal_capacity_kwh
    cycle_life_years = preset.indicative_cycle_life / equivalent_full_cycles_per_year
    return min(cycle_life_years, preset.indicative_calendar_life_years)


@dataclass(frozen=True)
class WaterTankSizing:
    volume_litres: float
    usable_delta_temperature_k: float
    capacity_kwh_th: float
    water_mass_kg: float


def size_water_tank(required_kwh_th: float, *, usable_delta_temperature_k: float = 40.0,
                    water_density_kg_m3: float = 1000.0,
                    specific_heat_kj_kg_k: float = 4.186) -> WaterTankSizing:
    """Size usable hot-water volume from sensible heat capacity."""
    vals=(required_kwh_th,usable_delta_temperature_k,water_density_kg_m3,specific_heat_kj_kg_k)
    if any(not isfinite(x) or x < 0 for x in vals) or any(x == 0 for x in vals[1:]):
        raise ValueError("Invalid water tank sizing input")
    mass=required_kwh_th*3600/(specific_heat_kj_kg_k*usable_delta_temperature_k)
    return WaterTankSizing(mass/water_density_kg_m3*1000,usable_delta_temperature_k,required_kwh_th,mass)


@dataclass(frozen=True)
class WaterTank:
    volume_litres: float
    minimum_temperature_c: float = 35.0
    maximum_temperature_c: float = 75.0
    ambient_temperature_c: float = 20.0
    standing_loss_w_per_k: float = 2.0
    heater_power_kw: float = 6.0
    heat_exchanger_power_kw: float = 6.0
    initial_temperature_c: float = 35.0
    water_density_kg_m3: float = 1000.0
    specific_heat_kj_kg_k: float = 4.186

    def validate(self):
        positive = ("volume_litres", "water_density_kg_m3", "specific_heat_kj_kg_k")
        nonnegative = (
            "standing_loss_w_per_k", "heater_power_kw", "heat_exchanger_power_kw",
        )
        temperatures = (
            "minimum_temperature_c", "maximum_temperature_c",
            "ambient_temperature_c", "initial_temperature_c",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in nonnegative:
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        for name in temperatures:
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if not self.minimum_temperature_c < self.maximum_temperature_c:
            raise ValueError("minimum_temperature_c must be below maximum_temperature_c")
        if not self.minimum_temperature_c <= self.initial_temperature_c <= self.maximum_temperature_c:
            raise ValueError("initial_temperature_c must be within operating range")

    @property
    def water_mass_kg(self):
        return self.volume_litres/1000*self.water_density_kg_m3

    @property
    def usable_capacity_kwh_th(self):
        return self.water_mass_kg*self.specific_heat_kj_kg_k*(self.maximum_temperature_c-self.minimum_temperature_c)/3600

    @property
    def heat_loss_kw_at_max_temperature(self):
        return self.standing_loss_w_per_k*max(0,self.maximum_temperature_c-self.ambient_temperature_c)/1000


@dataclass(frozen=True)
class WaterTankHour:
    temperature_c: float
    stored_energy_kwh_th: float
    charged_kwh_th: float
    delivered_kwh_th: float
    standing_loss_kwh_th: float
    unmet_heat_kwh_th: float


@dataclass(frozen=True)
class WaterTankSimulation:
    hours: tuple[WaterTankHour,...]
    final_temperature_c: float
    total_charged_kwh_th: float
    total_delivered_kwh_th: float
    total_losses_kwh_th: float
    total_unmet_heat_kwh_th: float


def simulate_water_tank(charge_power_kw: Sequence[float], heat_demand_kwh_th: Sequence[float],
                        tank: WaterTank, *, timestep_hours: float = 1.0) -> WaterTankSimulation:
    """Chronological single-node tank model; charge_power_kw is thermal input power."""
    tank.validate()
    if (
        len(charge_power_kw) != len(heat_demand_kwh_th)
        or not isfinite(timestep_hours)
        or timestep_hours <= 0
    ):
        raise ValueError("Series lengths must match and timestep must be finite and positive")
    mass=tank.water_mass_kg
    capacity_kj_k=mass*tank.specific_heat_kj_kg_k
    stored=(tank.initial_temperature_c-tank.minimum_temperature_c)*capacity_kj_k/3600
    max_energy=tank.usable_capacity_kwh_th
    rows=[]
    for i,(power,demand) in enumerate(zip(charge_power_kw,heat_demand_kwh_th)):
        if not isfinite(power) or not isfinite(demand) or power < 0 or demand < 0:
            raise ValueError(f"Invalid tank input at timestep {i}")
        temperature=tank.minimum_temperature_c+stored*3600/capacity_kj_k
        loss=tank.standing_loss_w_per_k*max(0,temperature-tank.ambient_temperature_c)*timestep_hours/1000
        stored=max(0,stored-loss)
        charged=min(power,tank.heater_power_kw)*timestep_hours
        charged=min(charged,max(0,max_energy-stored))
        stored+=charged
        delivered=min(demand,tank.heat_exchanger_power_kw*timestep_hours,stored)
        stored-=delivered
        unmet=demand-delivered
        temperature=tank.minimum_temperature_c+stored*3600/capacity_kj_k
        rows.append(WaterTankHour(temperature,stored,charged,delivered,loss,unmet))
    return WaterTankSimulation(tuple(rows),rows[-1].temperature_c if rows else tank.initial_temperature_c,
        sum(x.charged_kwh_th for x in rows),sum(x.delivered_kwh_th for x in rows),
        sum(x.standing_loss_kwh_th for x in rows),sum(x.unmet_heat_kwh_th for x in rows))



========================================================================================
FILE: eso/system.py
========================================================================================

"""Integrated chronological dispatch, sizing search and automation concept."""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import product
from math import isfinite

from .storage import BatterySpec


@dataclass(frozen=True)
class HybridSystemSpec:
    battery: BatterySpec
    sand_capacity_kwh_th: float = 0.0
    sand_charge_kw_th: float = 0.0
    sand_discharge_kw_th: float = 0.0
    sand_loss_fraction_per_day: float = 0.01
    water_capacity_kwh_th: float = 0.0
    water_charge_kw_th: float = 0.0
    water_discharge_kw_th: float = 0.0
    water_loss_fraction_per_day: float = 0.01
    electric_heater_efficiency: float = 0.98
    grid_available: bool = True
    grid_import_limit_kw: float | None = None

    def validate(self):
        self.battery.validate()
        nonnegative = (
            "sand_capacity_kwh_th", "sand_charge_kw_th", "sand_discharge_kw_th",
            "water_capacity_kwh_th", "water_charge_kw_th", "water_discharge_kw_th",
        )
        for name in nonnegative:
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        for name in ("sand_loss_fraction_per_day", "water_loss_fraction_per_day"):
            value = getattr(self, name)
            if not isfinite(value) or not 0 <= value < 1:
                raise ValueError(f"{name} must be finite and in [0, 1)")
        if (
            not isfinite(self.electric_heater_efficiency)
            or not 0 < self.electric_heater_efficiency <= 1
        ):
            raise ValueError("electric_heater_efficiency must be finite and in (0, 1]")
        if self.grid_import_limit_kw is not None and (
            not isfinite(self.grid_import_limit_kw) or self.grid_import_limit_kw < 0
        ):
            raise ValueError("grid_import_limit_kw must be finite and >= 0")


@dataclass(frozen=True)
class HybridHour:
    pv_kwh: float
    electric_load_kwh: float
    heat_load_kwh_th: float
    battery_soc: float
    battery_charge_kwh: float
    battery_discharge_kwh: float
    sand_soc: float
    sand_charge_kwh_th: float
    sand_delivered_kwh_th: float
    water_soc: float
    water_charge_kwh_th: float
    water_delivered_kwh_th: float
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float


@dataclass(frozen=True)
class HybridSimulation:
    hours: tuple[HybridHour, ...]
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
    renewable_used_kwh: float
    renewable_curtailed_kwh: float


def simulate_hybrid(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float],
                    heat_load_kwh_th: Sequence[float], spec: HybridSystemSpec, *,
                    timestep_hours: float = 1.0,
                    grid_available: Sequence[bool] | None = None) -> HybridSimulation:
    """PV-first dispatch with electrical battery and separate sand/water heat stores."""
    spec.validate()
    n = len(pv_kwh)
    if len(electric_load_kwh) != n or len(heat_load_kwh_th) != n or timestep_hours <= 0:
        raise ValueError("Series lengths must match and timestep must be positive")
    if grid_available is None:
        grid_available = [spec.grid_available] * n
    if len(grid_available) != n:
        raise ValueError("grid_available must match the time series length")

    b = spec.battery
    battery = b.capacity_kwh * b.initial_soc
    battery_min = b.capacity_kwh * b.min_soc
    battery_max = b.capacity_kwh * b.max_soc
    sand = water = 0.0
    rows = []
    total_import = total_export = unmet_e = unmet_h = used = curtailed = 0.0

    for i, (pv0, load0, heat0, grid) in enumerate(zip(
            pv_kwh, electric_load_kwh, heat_load_kwh_th, grid_available)):
        pv, load, heat = float(pv0), float(load0), float(heat0)
        if not all(isfinite(value) and value >= 0 for value in (pv, load, heat)):
            raise ValueError(f"Inputs must be finite and >= 0 at timestep {i}")
        surplus = max(0.0, pv - load)
        deficit = max(0.0, load - pv)

        batt_charge = min(surplus, b.max_charge_kw * timestep_hours,
                           max(0.0, battery_max - battery) / b.charge_efficiency)
        battery += batt_charge * b.charge_efficiency
        surplus -= batt_charge
        batt_discharge = min(deficit, b.max_discharge_kw * timestep_hours,
                              max(0.0, battery - battery_min) * b.discharge_efficiency)
        battery -= batt_discharge / b.discharge_efficiency
        deficit -= batt_discharge

        sand *= (1 - spec.sand_loss_fraction_per_day) ** (timestep_hours / 24)
        water *= (1 - spec.water_loss_fraction_per_day) ** (timestep_hours / 24)
        sand_heat = min(heat, spec.sand_discharge_kw_th * timestep_hours, sand)
        sand -= sand_heat
        heat_left = heat - sand_heat
        water_heat = min(heat_left, spec.water_discharge_kw_th * timestep_hours, water)
        water -= water_heat
        heat_left -= water_heat

        # Surplus PV first charges the water tank, then the sand store.
        water_electric = min(surplus, spec.water_charge_kw_th * timestep_hours /
                             spec.electric_heater_efficiency,
                             max(0.0, spec.water_capacity_kwh_th - water) /
                             spec.electric_heater_efficiency)
        water_charge = water_electric * spec.electric_heater_efficiency
        water += water_charge
        surplus -= water_electric

        sand_electric = min(surplus, spec.sand_charge_kw_th * timestep_hours /
                            spec.electric_heater_efficiency,
                            max(0.0, spec.sand_capacity_kwh_th - sand) /
                            spec.electric_heater_efficiency)
        sand_charge = sand_electric * spec.electric_heater_efficiency
        sand += sand_charge
        surplus -= sand_electric

        # Current-step charging may serve current-step heat demand, bounded by exchanger power.
        water_extra = min(heat_left, spec.water_discharge_kw_th * timestep_hours, water_charge)
        water -= water_extra
        heat_left -= water_extra
        sand_extra = min(heat_left, spec.sand_discharge_kw_th * timestep_hours, sand_charge)
        sand -= sand_extra
        heat_left -= sand_extra
        water_delivered = water_heat + water_extra
        sand_delivered = sand_heat + sand_extra
        heat_unmet = max(0.0, heat_left)

        if grid:
            grid_import = deficit if spec.grid_import_limit_kw is None else min(
                deficit, spec.grid_import_limit_kw * timestep_hours)
            unserved = max(0.0, deficit - grid_import)
            grid_export = surplus
        else:
            grid_import = 0.0
            unserved = deficit
            grid_export = 0.0
            curtailed += surplus
        total_import += grid_import
        total_export += grid_export
        unmet_e += unserved
        unmet_h += heat_unmet
        used += min(pv, load) + batt_discharge + water_electric + sand_electric
        rows.append(HybridHour(
            pv, load, heat, battery / b.capacity_kwh, batt_charge, batt_discharge,
            sand / spec.sand_capacity_kwh_th if spec.sand_capacity_kwh_th else 0.0,
            sand_charge, sand_delivered,
            water / spec.water_capacity_kwh_th if spec.water_capacity_kwh_th else 0.0,
            water_charge, water_delivered, grid_import, grid_export, unserved, heat_unmet))

    return HybridSimulation(tuple(rows), total_import, total_export, unmet_e, unmet_h,
                            used, curtailed)


@dataclass(frozen=True)
class CostAssumptions:
    battery_eur_per_kwh: float = 350.0
    sand_eur_per_kwh_th: float = 40.0
    water_tank_eur_per_kwh_th: float = 80.0
    unmet_electricity_penalty_eur_per_kwh: float = 1000.0
    unmet_heat_penalty_eur_per_kwh: float = 250.0


def optimize_storage_sizes(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float],
    heat_load_kwh_th: Sequence[float], *, battery_capacities_kwh: Sequence[float],
    sand_capacities_kwh_th: Sequence[float], water_capacities_kwh_th: Sequence[float],
    battery_power_ratio: float = 0.5, costs: CostAssumptions = CostAssumptions()):
    """Finite grid search over electrical battery, sand and hot-water capacities."""
    ranked = []
    for batt, sand, water in product(battery_capacities_kwh, sand_capacities_kwh_th,
                                     water_capacities_kwh_th):
        if batt <= 0:
            continue
        battery = BatterySpec(batt, batt * battery_power_ratio,
                              batt * battery_power_ratio, initial_soc=0.5)
        spec = HybridSystemSpec(battery, sand, sand, sand, water_capacity_kwh_th=water,
                                water_charge_kw_th=water, water_discharge_kw_th=water)
        sim = simulate_hybrid(pv_kwh, electric_load_kwh, heat_load_kwh_th, spec)
        capex = (batt * costs.battery_eur_per_kwh + sand * costs.sand_eur_per_kwh_th
                 + water * costs.water_tank_eur_per_kwh_th)
        score = (capex + sim.unmet_electricity_kwh * costs.unmet_electricity_penalty_eur_per_kwh
                 + sim.unmet_heat_kwh_th * costs.unmet_heat_penalty_eur_per_kwh)
        ranked.append({"battery_kwh": batt, "sand_kwh_th": sand, "water_kwh_th": water,
            "estimated_capex_eur": capex, "unmet_electricity_kwh": sim.unmet_electricity_kwh,
            "unmet_heat_kwh_th": sim.unmet_heat_kwh_th, "objective_score_eur": score})
    return sorted(ranked, key=lambda x: x["objective_score_eur"])


def automation_concept():
    return {
        "controller_options": ["Home Assistant", "Loxone", "Siemens LOGO!/S7", "Modbus/MQTT EMS"],
        "inputs": ["PV_power_kW", "house_load_kW", "battery_SOC_pct", "grid_available",
                   "sand_temperature_C", "water_tank_temperature_C", "heat_demand_kW_th",
                   "EV_charge_request_kW"],
        "outputs": ["battery_charge_limit_kW", "battery_discharge_limit_kW",
                    "sand_heater_power_limit_kW", "water_heater_power_setpoint_kW",
                    "EV_charge_limit_kW", "noncritical_load_shed_request"],
        "interlocks": ["Certified BMS protection remains autonomous",
                       "Independent thermal overtemperature cut-outs remain hardwired",
                       "Legionella hygiene cycle and anti-scald protection must be independently validated",
                       "Grid anti-islanding and electrical protection remain certified"],
        "fallback": "On communications loss, each device returns to manufacturer-approved local safe mode.",
    }



========================================================================================
FILE: integrations/sam/compare_eso_battery.py
========================================================================================

"""Diagnostic comparison of SAM Battery SOC against ESO's AC-side dispatch.

This is intentionally a first-order comparison, not independent validation:
ESO's constant charge/discharge efficiencies are mapped symmetrically from
the SAM run's average round-trip efficiency. Results characterize the
simplified ESO model against this SAM case; they do not prove SAM accuracy.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import PySAM.Battery as Battery

from eso.storage import BatterySpec, simulate_battery
from battery_smoke import build_daily_profile


def main() -> None:
    steps = 8760
    generation_day, dispatch_day = build_daily_profile()
    generation = generation_day * 365
    dispatch = dispatch_day * 365
    # Ensure PV minus load equals the negative of SAM's dispatch command:
    # negative SAM dispatch = charge, positive = discharge.
    load = [pv + command for pv, command in zip(generation, dispatch)]
    if any(value < 0 for value in load):
        raise RuntimeError("Fixture produced a negative electric load")

    model = Battery.default("CustomGenerationBatteryResidential")
    model.BatteryCell.batt_room_temperature_celsius = [20.0] * steps
    model.SystemOutput.gen = generation
    model.Load.load = load
    model.Lifetime.system_use_lifetime_output = 1
    model.Lifetime.analysis_period = 1
    model.BatteryDispatch.batt_dispatch_choice = 2
    model.BatteryDispatch.batt_custom_dispatch = dispatch
    model.execute(0)

    sam_output = model.Outputs.export()
    battery_system = model.BatterySystem.export()
    battery_cell = model.BatteryCell.export()

    capacity_kwh = float(battery_system["batt_computed_bank_capacity"])
    max_charge_kw = float(battery_system["batt_power_charge_max_kwac"])
    max_discharge_kw = float(battery_system["batt_power_discharge_max_kwac"])
    connection_mode = float(battery_system["batt_ac_or_dc"])
    initial_soc = float(battery_cell["batt_initial_SOC"]) / 100.0
    min_soc = float(battery_cell["batt_minimum_SOC"]) / 100.0
    max_soc = float(battery_cell["batt_maximum_SOC"]) / 100.0
    rte_percent = float(sam_output["average_battery_roundtrip_efficiency"])

    if connection_mode != 1.0:
        raise RuntimeError("This diagnostic requires an AC-connected SAM battery")
    if not 0 < rte_percent <= 100:
        raise RuntimeError(f"Unexpected SAM round-trip efficiency: {rte_percent}")

    # First-order mapping only: symmetric one-way efficiency inferred from
    # the SAM run's average round-trip efficiency.
    effective_one_way_efficiency = math.sqrt(rte_percent / 100.0)
    spec = BatterySpec(
        capacity_kwh=capacity_kwh,
        max_charge_kw=max_charge_kw,
        max_discharge_kw=max_discharge_kw,
        charge_efficiency=effective_one_way_efficiency,
        discharge_efficiency=effective_one_way_efficiency,
        min_soc=min_soc,
        max_soc=max_soc,
        initial_soc=initial_soc,
        chemistry="Li-ion (SAM default code 1)",
    )
    eso_result = simulate_battery(
        generation,
        load,
        spec,
        timestep_hours=1.0,
    )

    sam_soc = [float(value) for value in sam_output["batt_SOC"]]
    eso_soc = [float(row.soc) * 100.0 for row in eso_result.hours]
    sam_battery_power_ac = [
        float(value) for value in sam_output.get("batt_power", ())
    ]
    sam_conversion_efficiency = sam_output.get(
        "average_battery_conversion_efficiency"
    )
    if len(sam_soc) != steps or len(eso_soc) != steps:
        raise RuntimeError("SAM and ESO must both return 8,760 SOC samples")
    if not all(math.isfinite(value) for value in sam_soc + eso_soc):
        raise RuntimeError("Non-finite SOC value in SAM or ESO output")

    errors = [eso - sam for eso, sam in zip(eso_soc, sam_soc)]
    abs_errors = [abs(value) for value in errors]
    mae = mean(abs_errors)
    rmse = math.sqrt(mean(value * value for value in errors))
    max_abs_error = max(abs_errors)

    result = {
        "benchmark": "SAM_vs_ESO_residential_battery_SOC",
        "classification": "DIAGNOSTIC_ONLY_NOT_INDEPENDENT_VALIDATION",
        "engine": "NLR PySAM 8.0.0 / SSC Battery",
        "configuration": "CustomGenerationBatteryResidential",
        "steps": steps,
        "timestep_hours": 1,
        "boundary": "AC-connected; PV and load series are identical at ESO boundary",
        "sam_dispatch_sign": "negative=charge, positive=discharge",
        "efficiency_mapping": "sqrt(SAM average round-trip efficiency), symmetric one-way approximation",
        "parameters": {
            "capacity_kwh": capacity_kwh,
            "max_charge_kw_ac": max_charge_kw,
            "max_discharge_kw_ac": max_discharge_kw,
            "initial_soc_percent": initial_soc * 100.0,
            "minimum_soc_percent": min_soc * 100.0,
            "maximum_soc_percent": max_soc * 100.0,
            "sam_average_round_trip_efficiency_percent": rte_percent,
            "eso_charge_efficiency": effective_one_way_efficiency,
            "eso_discharge_efficiency": effective_one_way_efficiency,
        },
        "soc_error_percentage_points": {
            "mae": mae,
            "rmse": rmse,
            "max_absolute": max_abs_error,
            "mean_signed_eso_minus_sam": mean(errors),
        },
        "sam_soc_range_percent": [min(sam_soc), max(sam_soc)],
        "sam_battery_flow_diagnostics": {
            "average_battery_conversion_efficiency_percent": (
                float(sam_conversion_efficiency)
                if sam_conversion_efficiency is not None
                else None
            ),
            "batt_power_ac_min_kw": (
                min(sam_battery_power_ac) if sam_battery_power_ac else None
            ),
            "batt_power_ac_max_kw": (
                max(sam_battery_power_ac) if sam_battery_power_ac else None
            ),
            "mean_batt_power_ac_during_charge_command_kw": (
                mean(
                    power for power, command in zip(sam_battery_power_ac, dispatch)
                    if command < 0
                )
                if sam_battery_power_ac else None
            ),
            "mean_batt_power_ac_during_discharge_command_kw": (
                mean(
                    power for power, command in zip(sam_battery_power_ac, dispatch)
                    if command > 0
                )
                if sam_battery_power_ac else None
            ),
            "annual_charge_energy_kwh": sam_output.get("batt_annual_charge_energy"),
            "annual_discharge_energy_kwh": sam_output.get("batt_annual_discharge_energy"),
            "annual_energy_loss_kwh": sam_output.get("batt_annual_energy_loss"),
            "annual_system_energy_loss_kwh": sam_output.get("batt_annual_energy_system_loss"),
        },
        "eso_soc_range_percent": [min(eso_soc), max(eso_soc)],
        "energy_profile_kwh": {
            "pv_generation": sum(generation),
            "electric_load": sum(load),
            "commanded_charge": sum(max(0.0, -value) for value in dispatch),
            "commanded_discharge": sum(max(0.0, value) for value in dispatch),
            "eso_actual_charge": sum(row.charge_kwh for row in eso_result.hours),
            "eso_actual_discharge": sum(row.discharge_kwh for row in eso_result.hours),
        },
        "interpretation": (
            "SOC trajectory comparison only. The ESO efficiency was derived "
            "from the SAM run's average RTE, so this is a calibrated diagnostic, "
            "not an independent prediction or engine-accuracy acceptance test."
        ),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()



========================================================================================
FILE: integrations/breos/breos_smoke.py
========================================================================================

"""Windows smoke test for the optional BREOS 0.8.1 engine.

Uses a short deterministic synthetic weather/load profile. This checks API,
offline operation, PV model execution and both battery topologies; it is not
a site-yield estimate or an independent accuracy validation.
"""
from __future__ import annotations

import json
from importlib.metadata import version

import numpy as np
import pandas as pd
from pvlib.location import Location

from breos import BatteryConfig, calculate_pv_production_dc, get_module, simulate_energy_balance
from breos.weather import WEATHER_METADATA_KEY


def build_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    index = pd.date_range("2023-06-01", periods=24 * 7, freq="h", tz="Europe/Prague")
    hour = index.hour.to_numpy(dtype=float)
    daylight = np.clip(np.sin(np.pi * (hour - 6.0) / 12.0), 0.0, None)
    ghi = 750.0 * daylight
    weather = pd.DataFrame(
        {
            "ghi": ghi,
            "dni": 0.72 * ghi,
            "dhi": 0.28 * ghi,
            "temp_air": 21.0 + 7.0 * daylight,
            "wind_speed": np.full(len(index), 2.0),
        },
        index=index,
    )
    weather.attrs[WEATHER_METADATA_KEY] = {
        "radiation_time_basis": "instant",
        "timestamp_label_basis": "instant",
        "irradiance_time_offset_hours": 0.0,
    }
    load_w = 650.0 + np.where((hour >= 17.0) & (hour < 23.0), 500.0, 0.0)
    load = pd.DataFrame({"House": load_w}, index=index)
    battery_temperature = pd.Series(25.0, index=index, name="battery_temperature_c")
    return weather, load, battery_temperature


def run_case(
    *,
    coupling: str,
    pv_dc: pd.Series,
    load: pd.DataFrame,
    battery_temperature: pd.Series,
) -> dict[str, float | int | str]:
    common = {
        "nominal_energy_wh": 12_000.0,
        "min_soc": 0.10,
        "max_soc": 0.90,
        "charge_efficiency": 0.95,
        "discharge_efficiency": 0.95,
        "enable_replacement": False,
        "thermal_resistance_k_per_w": 0.05,
        "inverter_efficiency": 0.96,
        "inverter_ac_capacity_w": 4_000.0,
        "power_limit_c_rate": 0.5,
        "coupling": coupling,
    }
    if coupling == "ac":
        common.update(
            {
                "battery_inverter_ac_capacity_w": 3_000.0,
                "battery_inverter_efficiency": 0.96,
            }
        )
    battery = BatteryConfig(**common)
    frame, _total_pv_wh, _summary, replacements, _degradation = simulate_energy_balance(
        pv_dc=pv_dc,
        houseload=load,
        battery_config=battery,
        freq="h",
        temperature_series=battery_temperature,
        initial_energy_wh=6_000.0,
        execution_backend="python",
    )
    numeric = frame.select_dtypes(include=[np.number]).to_numpy(dtype=float)
    if not np.isfinite(numeric).all():
        raise RuntimeError(f"{coupling} battery run returned non-finite result values")
    if len(frame) != len(pv_dc):
        raise RuntimeError(f"{coupling} battery run returned an unexpected number of rows")

    charge_column = "PV_AC_To_Battery" if coupling == "ac" else "PV_DC_To_Battery"
    charge_wh = float(frame[charge_column].sum())
    discharge_wh = float(frame["Battery_AC_To_Load"].sum())

    # Reconcile PV energy at the correct electrical boundaries. In DC
    # coupling, PV can charge the battery before the PV inverter; in AC
    # coupling it passes through the PV inverter before the battery inverter.
    pv_dc_wh = float(frame["PV_DC"].sum())
    pv_dc_to_battery_wh = float(frame["PV_DC_To_Battery"].sum())
    pv_dc_to_inverter_wh = float(frame["PV_DC_To_Inverter"].sum())
    pv_dc_curtailed_wh = float(frame["PV_DC_Curtailed"].sum())
    pv_dc_residual_wh = pv_dc_wh - pv_dc_to_battery_wh - pv_dc_to_inverter_wh - pv_dc_curtailed_wh

    pv_ac_to_load_wh = float(frame["PV_AC_To_Load"].sum())
    pv_ac_export_wh = float(frame["PV_AC_Export"].sum())
    pv_ac_to_battery_wh = float(frame["PV_AC_To_Battery"].sum())
    pv_inverter_loss_wh = float(frame["PV_Direct_Inverter_Loss"].sum())
    pv_ac_output_wh = pv_ac_to_load_wh + pv_ac_export_wh + pv_ac_to_battery_wh
    pv_inverter_residual_wh = (
        pv_dc_to_inverter_wh - pv_ac_output_wh - pv_inverter_loss_wh
    )
    if abs(pv_dc_residual_wh) > max(1e-5, pv_dc_wh * 1e-8):
        raise RuntimeError(f"{coupling} PV DC energy balance residual is {pv_dc_residual_wh:.6f} Wh")
    if abs(pv_inverter_residual_wh) > max(1e-5, pv_dc_to_inverter_wh * 1e-8):
        raise RuntimeError(
            f"{coupling} PV inverter energy balance residual is {pv_inverter_residual_wh:.6f} Wh"
        )
    if charge_wh <= 0.0:
        raise RuntimeError(f"{coupling} battery did not charge in the test profile")
    if discharge_wh <= 0.0:
        raise RuntimeError(f"{coupling} battery did not discharge in the test profile")

    # BREOS distinguishes normalized SOC within the usable temperature/SOH-
    # derated window from absolute SOC relative to SOH-adjusted nameplate.
    # Do not infer either by dividing stored Wh by nominal capacity.
    soc_window = frame["Battery_SOC_Normalized"].to_numpy(dtype=float)
    soc_absolute = frame["Battery_SOC_Absolute"].to_numpy(dtype=float)
    if (
        not np.isfinite(soc_window).all()
        or not np.isfinite(soc_absolute).all()
        or float(np.min(soc_window)) < -1e-8
        or float(np.max(soc_window)) > 1.0 + 1e-8
    ):
        raise RuntimeError(
            f"{coupling} SOC window state is invalid: "
            f"normalized range {float(np.min(soc_window)):.6f}–{float(np.max(soc_window)):.6f}"
        )
    if replacements:
        raise RuntimeError(f"{coupling} smoke case unexpectedly replaced the battery")

    return {
        "coupling": coupling,
        "steps": int(len(frame)),
        "pv_dc_generation_kwh": pv_dc_wh / 1000.0,
        "pv_dc_to_battery_kwh": pv_dc_to_battery_wh / 1000.0,
        "pv_dc_to_inverter_kwh": pv_dc_to_inverter_wh / 1000.0,
        "pv_dc_curtailed_kwh": pv_dc_curtailed_wh / 1000.0,
        "pv_inverter_ac_output_kwh": pv_ac_output_wh / 1000.0,
        "pv_ac_to_load_kwh": pv_ac_to_load_wh / 1000.0,
        "pv_ac_export_kwh": pv_ac_export_wh / 1000.0,
        "pv_ac_to_battery_kwh": pv_ac_to_battery_wh / 1000.0,
        "pv_dc_balance_residual_wh": pv_dc_residual_wh,
        "pv_inverter_balance_residual_wh": pv_inverter_residual_wh,
        "battery_charge_path_input_kwh": charge_wh / 1000.0,
        "battery_charge_path_side": "AC" if coupling == "ac" else "DC",
        "battery_ac_discharge_energy_kwh": discharge_wh / 1000.0,
        "soc_usable_window_min_pct": float(np.min(soc_window) * 100.0),
        "soc_usable_window_max_pct": float(np.max(soc_window) * 100.0),
        "soc_absolute_min_pct": float(np.min(soc_absolute) * 100.0),
        "soc_absolute_max_pct": float(np.max(soc_absolute) * 100.0),
        "soc_absolute_final_pct": float(soc_absolute[-1] * 100.0),
    }


def main() -> None:
    weather, load, battery_temperature = build_inputs()
    location = Location(latitude=49.5, longitude=17.1, tz="Europe/Prague", altitude=250)
    pv_dc = calculate_pv_production_dc(
        weather_data=weather,
        location=location,
        tilt=35.0,
        surface_azimuth=180.0,
        n_modules=9,
        pv_params=get_module("Suntech_STP550S_STC"),
        freq="h",
        solar_position="weather",
        temperature_model="faiman",
    )
    if len(pv_dc) != len(weather) or not np.isfinite(pv_dc.to_numpy(dtype=float)).all():
        raise RuntimeError("BREOS PV model returned invalid DC power values")
    if float(pv_dc.max()) <= 0.0:
        raise RuntimeError("BREOS PV model did not produce positive DC power")

    results = {
        "engine": "BREOS",
        "version": version("breos"),
        "weather": "synthetic 168-hour offline fixture; not a yield estimate",
        "pv_module": "Suntech_STP550S_STC",
        "pv_modules": 9,
        "pv_dc_peak_w": float(pv_dc.max()),
        "pv_dc_energy_kwh": float(pv_dc.sum() / 1000.0),
        "cases": [
            run_case(
                coupling="dc",
                pv_dc=pv_dc,
                load=load,
                battery_temperature=battery_temperature,
            ),
            run_case(
                coupling="ac",
                pv_dc=pv_dc,
                load=load,
                battery_temperature=battery_temperature,
            ),
        ],
        "status": "BREOS_WINDOWS_SMOKE_TEST_PASSED",
        "validation_status": "API_EXECUTION_ONLY_NOT_A_MODEL_VALIDATION",
    }
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
