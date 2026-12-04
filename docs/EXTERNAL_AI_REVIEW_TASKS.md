# External AI review tasks — Energy System Optimizer Pro

These are independent review briefs for external assistants (Grok, Claude or another capable model). They are optional parallel reviews; the implementation plan does not depend on them.

**Reviewers must not edit the repository or claim to have executed code unless they actually did so.** Return findings with exact source links, immutable commit/tag references and reproducible reasoning.

## Task A — Grok: independent PV and battery engine audit

### Objective
Independently verify the SAM/PySAM and BREOS audit and identify the best technical path for ESO's PV and battery reference calculations.

### Project context
- ESO repository: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro
- Branch: `feat/multi-technology-storage-core`
- Canonical plan: `docs/TECHNICAL_INTEGRATION_PLAN.md`
- Current ESO Python minimum: >=3.10; core dependencies must remain lightweight.
- ESO battery baseline: `eso/storage.py`, class `BatterySpec` and `simulate_battery`; current abstraction is AC-side chronological dispatch.
- Hydrogen is explicitly out of scope.

### Pinned audit snapshots
- SAM: https://github.com/NatLabRockies/SAM/tree/784177b634fa1475fda6672b70595e087a238aea
- BREOS: https://github.com/Str4vinci/breos/tree/721b55d4332616ba9b543691ea2558f13a742a6b
- PySAM source: https://github.com/NatLabRockies/pysam/tree/21e04336c6f179869ae36fa36a22486d12806ebd
- Current PySAM docs: https://nrel-pysam.readthedocs.io/en/main/
- Current PySAM candidate package: `NLR-PySAM==8.0.0`, import namespace `PySAM`.
- BREOS current development snapshot declares Python >=3.11.5; ESO currently requires >=3.10.
- Current ESO POC: `integrations/sam/battery_smoke.py`, pinned requirements in `integrations/sam/requirements.txt`, Windows workflow `.github/workflows/sam-poc.yml`.

### Questions to answer
1. Verify current SAM SSC/PySAM modules and versions suitable for standalone PVWatts and detailed PV/battery simulation.
2. Identify exactly which PySAM model(s) should be used for: (a) PV-only production, (b) battery-only controlled dispatch, (c) PV plus behind-the-meter battery.
3. Map SAM/PySAM input/output variables and units for battery capacity, usable SOC window, charge/discharge power, efficiencies, AC/DC coupling, initial SOC, temperature, degradation and energy flows.
4. Verify custom dispatch sign convention, timestep rules, required array lengths, and the difference between `Battery`, `BatteryStateful`, `Pvwattsv8` and hybrid modules.
5. Audit BREOS source and identify whether its PV and battery physics can be called independently with ESO-supplied time series, without hidden weather download, load-profile scaling or economics assumptions.
6. Verify BREOS's current release, Python requirement, dependency constraints, license and whether its API is stable enough to embed.
7. Recommend a fair numerical benchmark design that isolates PV model error from battery dispatch policy differences.
8. Recommend a Windows deployment strategy for optional PySAM and BREOS workers. Explicitly consider PySAM native binary compatibility, package footprint, Python version and offline operation.
9. Identify any material technical errors or omissions in the current ESO audit.

### Required output
- Executive verdict: SAM/PySAM vs BREOS vs both.
- A variable/unit mapping table.
- Exact minimal Python example(s) based on the pinned version, with all required inputs and no network calls.
- A benchmark fixture definition and acceptance metrics.
- License/runtime/dependency findings with primary-source links.
- Risks, unknowns and explicit items that still require execution.
- A final recommendation: ADOPT / ADAPT / REFERENCE_ONLY / REJECT for each candidate.

Do not claim numerical validation without executing both models on identical data. Do not treat different dispatch strategies or AC/DC boundaries as physics errors.

---

## Task B — Claude: independent thermal-engine, architecture and licensing audit

### Objective
Critically review EnergyPlus, Modelica Buildings, Modelica Sand and OpenTerrace for ESO's water and sand thermal storage, with particular focus on physical applicability, integration complexity, Windows distribution and license risk.

### Project context
- ESO repository: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro
- Branch: `feat/multi-technology-storage-core`
- Canonical plan: `docs/TECHNICAL_INTEGRATION_PLAN.md`
- Current ESO water model is a simplified one-node model in `eso/advanced_storage.py`.
- Current ESO sand model is a lumped sensible-heat / standing-loss model.
- Desired product: free/open-source Windows desktop program for households and small sites, with a simple installer and optional local/offline operation.
- Hydrogen is explicitly out of scope.

### Pinned audit snapshots
- EnergyPlus: https://github.com/NatLabRockies/EnergyPlus/tree/8accd24bc32638e48ceb56d0f38b3c03a4b11818
- Modelica Buildings: https://github.com/lbl-srg/modelica-buildings/tree/78ae06419462eeed5f882db4e10bd1e6345ba034
- Modelica Sand: https://github.com/sbslab/modelica-sand/tree/7f6dc040106c6a21471c8f1d756ada0d49d9a3ec
- OpenTerrace: https://github.com/OpenTerrace/openterrace-python/tree/236ea5dde7e30db85367849f92645760823485b3

### Known issues to verify
- Modelica Sand README references Buildings Library 9.0.0; current Buildings docs are at 14.0.0. Compatibility must be tested, not assumed.
- Modelica Sand example is a high-temperature particle plant (nominal sand temperature around 1,200 °C), with conveyor, heater controls, heat exchangers and stratified tank. It may not represent a domestic low-temperature stationary sand tank.
- OpenTerrace pinned source has GPL-3.0 text in `LICENSE.txt` while `pyproject.toml` declares MIT. Treat as blocked until rights-holder clarification and repository metadata correction.
- Static inspection suggested `Phase.select_h_coeff` may reference undefined `correlation` rather than its `h_exp` parameter; this has not been reproduced.
- EnergyPlus and Modelica Buildings both offer stratified tank modelling, but their ports, node models, solver/time-step behavior and outputs may differ.
- No engine has yet been numerically benchmarked or packaged in ESO.

### Questions to answer
1. Compare EnergyPlus stratified water tanks and Modelica Buildings stratified/enhanced/internal-HX tanks by equations, assumptions, validation and output availability.
2. Which is easiest to invoke headlessly from a Windows desktop application with no user-installed development toolchain?
3. Can Modelica Buildings models be exported to FMU with a practical open-source toolchain? What FMI runtime and redistributable components are required?
4. Is EnergyPlus viable as an optional bundled executable or separate worker? Quantify package/dependency/setup complexity and API stability.
5. Inspect Modelica Sand's actual physical system and determine whether any component can model a stationary low-temperature sand store without a major rewrite.
6. Inspect OpenTerrace's numerical method, spatial dimensionality, fluid/solid coupling, wall boundary losses, heat-transfer coefficient and pressure-drop treatment. Assess its suitability for an actual packed-bed sand battery.
7. Resolve the OpenTerrace license conflict as far as public evidence permits. Explain what written confirmation is needed and what distribution options remain if GPL-3.0 is authoritative. Do not offer process isolation as a legal workaround.
8. Design comparable water and sand benchmark fixtures, including analytical energy-balance checks, initial profiles, ports/flows, node counts, thermal properties and solver tolerances.
9. Recommend which engine should be ADOPTED, ADAPTED, REFERENCE_ONLY or REJECTED for each technology.
10. Identify hidden engineering and packaging risks not already in the plan.

### Required output
- Comparison tables for water and sand.
- Governing equations and physical assumptions, with source references.
- Validation evidence and known limitations.
- Windows/headless/FMU deployment architecture and dependency footprint.
- License analysis with exact license files and a conservative recommendation.
- Reproducible benchmark cases and predeclared acceptance criteria.
- A clear decision for each candidate, including why it is or is not suitable for ESO's intended domestic use case.

Do not claim that a model has been run or validated unless it was actually executed. Distinguish source inspection, published validation and your own numerical tests.


## Current execution evidence to account for (2026-12-05)

A Windows x64 / CPython 3.11.9 run of NLR-PySAM 8.0.0 now succeeds with `CustomGenerationBatteryResidential` and `batt_dispatch_choice=2` (InputBatteryPower). It returns 12.4564 kWh, 5.19017 kW AC charge, 4.78326 kW AC discharge, AC-connected Li-ion, SOC limits 30–95%, initial SOC 50%.

A calibrated diagnostic comparison against ESO reports SOC MAE 0.69193 percentage points, RMSE 1.06269 pp and maximum deviation 3.27052 pp. ESO's one-way efficiency was derived from the SAM run's average RTE (91.7993%) using a symmetric square-root mapping. This is **not independent validation**.

A previous comparison using `batt_dispatch_choice=3` was invalid because current PySAM docs require `batt_custom_dispatch` with choice 2; choice 3 uses separate manual-dispatch schedule fields. The earlier 42.02 pp deviation was withdrawn. Independent reviewers should verify this correction and critically assess the current calibrated methodology rather than repeat the invalid result.

Full report: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/blob/feat/multi-technology-storage-core/integrations/sam/POC_RESULTS.md


Additional PV execution evidence:
- PySAM PVWatts V8 now passes on Windows Server 2025 x64 / CPython 3.11.9 using an in-memory synthetic 8,760-hour weather dictionary.
- Hourly AC output integrates exactly to the module's annual AC output (4,369.3914 kWh for the synthetic case).
- This is only an API/native-engine smoke test; the weather is not a real TMY/EPW record and no PV yield comparison with ESO has been performed.
- Full result: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/blob/feat/multi-technology-storage-core/integrations/sam/PVWATTS_POC_RESULTS.md
