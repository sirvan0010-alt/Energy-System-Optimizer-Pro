# Roadmap

## Phase 0A — Specialist engine audit and integration (new priority)
- [x] Initial SAM / SSC / PySAM source and license audit; optional PySAM 8.0.0 Windows battery execution POC passed\n- [x] Run PySAM PVWatts V8 synthetic-weather Windows execution POC (API/native engine passed; synthetic data only)\n- [ ] Pin real TMY/EPW or measured weather and perform controlled PVWatts-versus-ESO hourly benchmark\n- [ ] Compare SAM PVWatts and ESO PV production on identical real weather, orientation and system inputs\n- [x] Run calibrated diagnostic SAM-vs-ESO residential battery SOC comparison (MAE 0.69 pp; independent validation remains pending)\n- [ ] Repeat battery comparison with independent efficiency inputs, multiple C-rates/SOC windows/temperatures and energy-flow balance checks
- [ ] Audit BREOS for PV/battery models, module boundaries, dependencies and Python >=3.11.5 requirement
- [ ] Audit EnergyPlus stratified hot-water tank model and headless Windows execution
- [ ] Audit Modelica Buildings stratified tank models and FMU export/runtime
- [ ] Audit Modelica Sand package and compatibility with current Buildings Library
- [ ] Resolve OpenTerrace license conflict between GPL-3.0 LICENSE.txt and MIT package metadata before any integration
- [ ] Freeze identical benchmark inputs for PV/battery, water tank and packed-bed sand
- [ ] Compare existing ESO models with analytical baselines and selected reference engines
- [ ] Define normalized, unit-safe adapter request/result contract
- [ ] Record ADOPT / ADAPT / REFERENCE_ONLY / REJECT decision for each candidate
- [ ] Implement optional adapters only after technical, license, benchmark and Windows packaging gates pass
- [ ] Build ESO optimizer and UI above adapters; do not bind UI directly to external engines

See [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md) for audit criteria, benchmark cases, initial findings and work packages.


## Phase 0 — Repository foundation (current)
- [x] Public project scope and vendor-neutral principles
- [x] Per-project technology selection states
- [x] Initial Python package and Streamlit configurator
- [x] Transparent annual screening calculation
- [x] Basic unit tests and safety limitations

## Phase 1 — Reliable project data model and location
- [ ] Address / map-pin / coordinate input with user confirmation
- [ ] Geocoding, timezone and elevation metadata
- [ ] Location privacy controls; no silent device GPS
- [ ] Weather/resource provider abstraction and provenance metadata
- [ ] PVGIS solar and temperature adapter proof-of-concept
- [ ] Historical weather chronology and user-uploaded CSV/EPW
- [ ] Roof planes, shading, terrain, land and plant-room constraints
- [ ] Wind screening data and explicit on-site measurement workflow (regional maps are screening only)
- [ ] Hydrology inputs: measured flow, head, seasonal variation and ecological flow
- [ ] Measured load profiles and import formats (CSV)
- [ ] Building heat-loss input separated from annual heat demand
- [ ] Tariffs, grid limits, export limits and connection phase/current
- [ ] Versioned project JSON schema and validation

## Phase 2 — Chronological simulation
- [ ] Hourly PV generation with orientation, tilt and shading
- [x] First chronological wind-turbine power-curve simulator and unit tests added (site validation pending)
- [ ] Integrate wind generation with PV, electrical loads, battery, grid and outage dispatch
- [ ] Validate wind power curves and hub-height resource conversion against independent data
- [ ] Heat-pump temperature-dependent COP and capacity maps
- [ ] Hot-water tank thermal state and losses
- [ ] Battery charge/discharge efficiency, power limits and degradation
- [ ] EV connection windows and charging schedule
- [ ] Grid import/export, curtailment and outage scenarios
- [ ] Multi-year correlated weather and load chronology

## Phase 3 — Optimization and off-grid engine
- [ ] Candidate capacity ranges per enabled technology
- [ ] Cost, self-sufficiency, resilience and emissions objectives
- [ ] Pareto-front comparison instead of one opaque score
- [ ] Sensitivity analysis and uncertainty bands
- [ ] PyPSA integration proof-of-concept
- [ ] Dedicated off-grid / 100% renewable design mode
- [ ] Seasonal storage: water, sand, building thermal mass and other validated thermal options
- [ ] 3/7/14/30-day and custom outage stress tests
- [ ] Explicit annual, hourly, critical-load and fuel-independence metrics
- [ ] Explain infeasibility and unmet-load periods

## Phase 4 — Equipment catalog
- [ ] Vendor-neutral technology archetypes
- [ ] Manufacturer/product records with provenance
- [ ] Compatibility and interface constraints
- [ ] User-defined custom equipment

## Phase 5 — Automation planner
- [ ] Loxone architecture and interface matrix
- [ ] Siemens LOGO!/S7 architecture and I/O sizing
- [ ] Home Assistant / MQTT / Modbus architecture
- [ ] Generic PLC/EMS and no-automation options
- [ ] Control modes, priorities, fallback and fail-safe matrix
- [ ] Exportable I/O list and point schedule

## Phase 6 — Reports and release quality
- [ ] Scenario comparison and printable report
- [ ] Localization and units
- [ ] CI, coverage and static analysis
- [ ] Documentation, examples and contribution guide
- [ ] Beta release only after validation against reference cases

## Non-goals for early versions

- Replacing certified electrical/building design.
- Automatic deployment of PLC safety logic.
- Claiming guaranteed savings or payback from generic defaults.
- Recommending wind turbines without site wind evidence.
- Claiming off-grid autonomy from annual net-energy balance alone.


## Thermal component domain model (new work package)

- [x] Define residential-first thermal source, converter, storage, distribution and load catalog
- [x] Define typed thermal/electrical/fuel port vocabulary and initial compatibility rules
- [x] Add machine-readable generic archetypes in `eso/catalogs/thermal_components.yaml`
- [ ] Add schema validation and catalog consistency tests
- [ ] Implement graph-level port compatibility validation (before simulation)
- [x] Define shared versioned simulation contract v1.0.0 and common energy-balance residual helper; battery and lumped sand storage now expose per-step and maximum residuals
- [x] Add per-step and whole-run energy-balance diagnostics to the single-node hot-water tank; cap standing loss at available stored energy
- [ ] Extend balance diagnostics to hybrid electrical/thermal dispatch and wind models
- [ ] Implement validated thermal component models incrementally (heat pumps, direct electric, boilers, emitters, tanks)
- [ ] Integrate thermal network with chronological building and electrical dispatch

Scope exclusions: hydrogen, oil-fired boilers, solar-thermal collectors, gas/biogas cogeneration and domestic biogas production. LPG boiler remains included.

See [THERMAL_TECHNOLOGY_CATALOG.md](THERMAL_TECHNOLOGY_CATALOG.md) for the domain catalog and [../eso/catalogs/thermal_components.yaml](../eso/catalogs/thermal_components.yaml) for machine-readable archetypes.


## Wind generation module

- [x] Add generic horizontal-/vertical-axis wind turbine archetype to `eso/catalogs/generation_components.yaml`
- [x] Add chronological power-curve simulator in `eso/wind.py` with hub-height power-law conversion, availability and downstream electrical losses
- [x] Add unit tests for cut-in/rated/cut-out, interpolation, hub-height conversion, availability and invalid inputs
- [x] Document model assumptions and site-assessment limitations in [WIND_GENERATION_MODEL.md](WIND_GENERATION_MODEL.md)
- [ ] Run the new tests in CI and fix any failures
- [ ] Add timestamp-aware weather inputs, provenance and multi-year resource data
- [ ] Integrate wind generation into the whole-system electrical dispatch and off-grid optimizer
- [ ] Add turbine candidate sizing, uncertainty and low-wind resilience analysis

The first simulator is a screening model. It requires a documented manufacturer/test power curve and representative wind time series; it does not infer a viable turbine from regional mean wind speed.
