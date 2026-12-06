# Energy System Optimizer Pro — complete development roadmap

**Product target:** free, open-source, vendor-neutral Windows desktop application for designing and comparing residential, cottage, small-business and off-grid energy systems. Users select the technologies and constraints; the program performs transparent chronological simulations, sizing and multi-objective comparison. The released application should work offline for core calculations and must not require users to install Python or development tools.

**Current maturity:** experimental Python library and Streamlit prototype. Several component and integrated dispatch models, archived PVGIS weather fixtures and a first fixed-plane pvlib PVWatts simulator now exist. Independent PV validation, full location/weather ingestion, validated multi-year simulation, optimization, final GUI and Windows installer remain incomplete. No result should be presented as a certified design.



**Český vývojový plán před GUI (13 hlavních bodů):** [docs/PLAN_VYVOJE_PRED_GUI_CZ.md](PLAN_VYVOJE_PRED_GUI_CZ.md). Tento dokument je průběžně aktualizovaný stavový plán; bod 1 je dokončení fyzikálního modelu pískové baterie. Rešerše modelů pískového lože: [docs/SAND_BED_MODEL_REFERENCES_CZ.md](SAND_BED_MODEL_REFERENCES_CZ.md). Předběžná analýza rizik: [docs/SAND_BATTERY_FMEA_CZ.md](SAND_BATTERY_FMEA_CZ.md). Kalibrační metodika: [docs/SAND_BATTERY_CALIBRATION_CZ.md](SAND_BATTERY_CALIBRATION_CZ.md). Materiálové důkazy a mezery pro filtrační písek: [docs/SAND_BATTERY_MATERIAL_DATA_CZ.md](SAND_BATTERY_MATERIAL_DATA_CZ.md). Stav technického dokončení a otevřené validační brány: [docs/SAND_BATTERY_COMPLETION_STATUS_CZ.md](SAND_BATTERY_COMPLETION_STATUS_CZ.md).

## Non-negotiable scope decisions

- Included technology families: PV, small wind, micro-hydro where a measured resource exists, grid import/export, electrical batteries, thermal water/sand/building/PCM storage, heat pumps, direct electric heating, natural-gas/LPG/biomass boilers, district heat, EV flexibility and automation.
- Explicit exclusions: hydrogen in every form, oil-fired/heating-oil boilers, solar-thermal collectors, gas/biogas cogeneration, biogas CHP and domestic biogas production.
- LPG boiler remains included.
- A thermal store stores heat, not electricity. Electricity generation from stored heat requires an explicitly modelled conversion device and its losses.
- Annual net-energy balance is not autonomy. The engine must use chronological weather/load profiles and report unmet energy, outages and fuel dependence.
- No fabricated manufacturer performance curves, costs or equipment records. Every non-user-supplied value needs a source, date, geography, unit and confidence label.
- Safety protections remain in certified local equipment/controllers; the optimizer is supervisory only.

---

## Phase 0 — Repository, product and model foundations

- [x] Public project scope and vendor-neutral principles
- [x] Per-project technology selection states and technology-neutral approach
- [x] Initial Python package and Streamlit configurator
- [x] Basic annual screening calculation
- [x] Initial tests and safety limitations
- [x] Shared simulation contract v1.0.0 and energy-balance helper
- [x] Battery, lumped sand and single-node water-tank per-step balance diagnostics
- [x] Integrated electrical-bus and thermal-bus residual diagnostics
- [x] Explicit battery, sand-store and water-store residuals in integrated dispatch
- [x] Heat-pump, electric-boiler and LPG-boiler screening component models
- [x] Thermal conversion diagnostics: heat-pump ambient heat uptake and boiler conversion losses
- [x] PV + wind interval-energy input, battery, grid/outage and thermal-store dispatch integration
- [x] Allow storage-size optimizer to accept a configured system template so heat sources, grid limits and dispatch settings are retained during candidate evaluation
- [x] Add deterministic 1,000-scenario randomized integrated electrical/thermal/storage balance test (CI PASS on commit 1fcbae059d73c5a42bfa276fa03809192865b17e)
- [ ] Add serialized scenario schema with schema version, model versions and input hashes
- [ ] Add timestamped interval objects (UTC, half-open intervals, N+1 state arrays) to runtime APIs
- [ ] Add per-step status and diagnostics consistently to every component model
- [ ] Add strict unit types or validated schemas for kWh_e, kWh_th, kWh_LHV, kW_e and kW_th

## Phase 0A — Specialist engines and independent validation\n\nConsolidated five-engine decision record: [`docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md`](ENGINE_AUDIT_DECISIONS_2026-12-05.md). SAM/PySAM and BREOS have Windows execution/accounting POCs; EnergyPlus and Modelica runtime/FMUs have not yet been executed in ESO.

External engines are reference/golden-data sources first, not default runtime dependencies.

- [x] Initial SAM / SSC / PySAM source and license audit
- [x] PySAM 8.0.0 Windows battery execution POC
- [x] PVWatts V8 synthetic-weather API/native execution POC (execution only, not yield validation)
- [x] BREOS synthetic PV/battery execution and accounting POC (accounting only)
- [x] Document PVGIS TMY benchmark specification for Prostějov reference coordinates
- [x] Fetch and archive default SARAH-3 and explicit ERA5 PVGIS TMY responses, request metadata and SHA-256 (Prostějov reference point)
- [x] Verify source-hour labels, monthly source-year switches, 8,760-hour non-leap chronology and signed irradiance-offset semantics; add offline parser and full-fixture SHA tests
- [x] Run diagnostic pvlib/SAM PVWatts comparison on identical archived ERA5 TMY, orientation, system inputs and interval data
- [x] Record diagnostic PVGIS ERA5 pvlib/SAM comparison: Variant B annual residual +1.9937%, Variant A -5.3083%; preserve hourly RMSE/peak metrics and classify as cross-engine diagnostic, not accuracy validation
- [ ] Decompose remaining differences (transposition/effective irradiance, module/IAM/spectral behavior, inverter and losses) and pre-register independent acceptance tolerances
- [x] Add first analytical PV checks: horizontal-plane POA/GHI identity and zero-irradiance night/NOCT behavior
- [ ] Expand analytical PV cases and compare ESO output against independent engine and measured data
- [x] Calibrated diagnostic SAM-vs-ESO battery SOC comparison (not independent validation)
- [ ] Repeat battery comparison with independent datasheet efficiencies, multiple C-rates, SOC windows, temperatures and random dispatch
- [ ] Add battery energy-flow and storage-state reference comparisons independent of SAM calibration
- [x] Source-level audit of EnergyPlus stratified hot-water tank and preparation of WATER-A/WATER-B reference case specifications (see `docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md`); executable IDF/Windows POC still pending
- [ ] Implement and validate ESO-owned multi-node water-tank model against analytical no-flow/standing-loss cases
- [ ] Compare the validated ESO multi-node tank against EnergyPlus WATER-A/WATER-B reference outputs (EnergyPlus is an oracle, not the product model)
- [ ] Resolve OpenTerrace licence conflict upstream before considering any use (BLOCKED; no integration or bundling; MIT metadata alone is insufficient)
- [x] Source-level audit of Modelica Buildings and Modelica Sand; Buildings FMU and Sand compatibility/runtime POCs remain pending
- [ ] Freeze reference fixtures with source version, inputs, input hash, units, timestamps and model configuration
- [x] Record preliminary ADOPT / ADAPT / REFERENCE_ONLY / REJECT decisions for all audited engines in `docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md`
- [ ] Keep SAM/PySAM and EnergyPlus out of the v1 end-user installer unless a later explicit decision changes this

## Phase 1 — Project data, location and resource inputs

- [ ] Guided project wizard: home, cottage, workshop, small business, land/standalone site
- [ ] User-confirmed address, map pin or coordinates; never silently use device GPS
- [ ] Geocoding, timezone, elevation and location provenance
- [ ] Privacy controls and explicit consent before external resource requests
- [ ] Weather/resource provider interface with source, timestamp, resolution, licence and uncertainty
- [ ] PVGIS solar and temperature adapter
- [ ] User-imported CSV/EPW weather and measured wind data
- [ ] Historical weather chronology and multi-year weather selection
- [ ] Roof planes: azimuth, tilt, area, shading and horizon
- [ ] Land, terrain, obstacles, plant-room and equipment-placement constraints
- [ ] Wind screening plus hub-height profile, turbulence/obstacle prompts and on-site measurement workflow
- [ ] Hydrology inputs: measured flow, net head, seasonal flow, ecological flow and permission flags
- [ ] Electrical load profiles: CSV import, tariffs, phases, breaker/current and grid import/export limits
- [ ] Heat demand profiles and building heat-loss input kept distinct from annual consumption
- [ ] DHW, EV charging and controllable-load profiles
- [ ] Fuel price, availability and delivery constraints
- [ ] Versioned project JSON schema, migrations and validation


### Project-document import concept — design only, implementation deferred

The product backlog includes a future workflow in which users can upload project documentation and technical records supplied by their designer. This is a concept only and must not be implemented during the current validation phase.

Potential inputs: PDF drawings and technical reports, IFC/BIM, DXF/DWG where licensing and parser support permit, XLSX/CSV schedules, PENB/energy certificates, equipment schedules, bills and measured load data.

Future processing stages: safe file intake and inventory; text/table/drawing extraction; geometry and envelope candidate model; provenance for every extracted value; confidence and uncertainty labels; explicit distinction between source values, machine-extracted values and estimates; user review/correction; versioned building model; then energy-system scenario generation. Unknown dimensions must never be silently inferred. The output is a conceptual energy-system proposal, not a certified building design or construction documentation.

## Phase 2 — Component models and chronological simulation

### Electrical generation and grid

- [x] Wind-turbine power-curve screening simulator with hub-height approximation and availability
- [x] Integrated dispatcher accepts wind interval-energy profile alongside PV
- [ ] Timestamped wind resource adapter and provenance
- [ ] Wind curve source metadata, air-density correction and independent validation
- [x] First fixed-plane pvlib PVWatts production model with tilt/azimuth, SAPM cell temperature, inverter clipping and DC losses
- [x] Add selectable Perez transposition and SAM-NOCT cell-temperature model paths for cross-engine comparison
- [ ] Extend PV module/inverter production model with shading, horizon, AOI/spectral effects and product-specific parameters
- [ ] pvlib production model independently validated against SAM and real TMY
- [ ] Micro-hydro generation from measured flow/head/efficiency profiles
- [ ] Grid import/export, export caps, import caps, curtailment and outages
- [ ] Electrical bus voltage/phase constraints only where sufficient input data exists

### Electrical storage and mobility

- [x] Chronological AC-side battery charge/discharge with SOC, efficiency, power limits and storage residuals
- [x] Parameterized battery thermal state, temperature-based power derating and separate thermal/energy balance diagnostics (`eso/battery_lifecycle.py`)
- [x] Parameterized cycle/calendar capacity fade, EFC accounting, Arrhenius calendar-temperature factor and end-of-life dispatch stop; coefficients are required user inputs, not invented chemistry defaults
- [ ] Integrate temperature/SOH-aware battery state into `simulate_hybrid` while preserving the existing simplified API
- [ ] Product-specific chemistry, inverter and operating-window records with provenance
- [ ] Validate temperature/C-rate/DoD/calendar ageing parameters against primary manufacturer data and independent measurements
- [ ] Add independent SAM/BREOS comparison cases across multiple C-rates, SOC windows, temperatures and dispatch profiles; keep cross-engine comparisons classified as diagnostics unless measured truth is available
- [ ] Battery replacement scheduling, residual capacity, lifecycle cash flow and LCOS/NPV after energy-model validation
- [ ] EV charging windows and smart charging
- [ ] V2H/V2G only where exact vehicle, charger and local rules support it

### Heat sources, storage and delivery

- [x] Heat-pump screening model with temperature/COP interpolation and rated thermal output
- [x] Electric resistance boiler model with efficiency and conversion loss
- [x] LPG boiler model with fuel input on kWh_LHV basis and conversion loss
- [x] Heat-pump ambient heat uptake diagnostic
- [x] Water-tank single-node sizing and temperature simulation with standing loss
- [x] Integrated lumped sand/water storage state, power limits and standing losses
- [ ] Heat-pump manufacturer maps: capacity/COP vs outdoor and leaving-water temperature, defrost and modulation
- [ ] Ground/water-source heat pump source-loop models and pump energy
- [ ] Natural-gas, wood, pellet and wood-chip boiler performance/fuel models
- [ ] Fireplace and hydronic insert batch-burn/buffer model
- [ ] Stratified water tank (10–20 nodes initially), inlet mixing, conduction, inversion mixing and ports
- [ ] DHW draw profiles, hygiene/Legionella schedule and anti-scald constraints
- [x] Add isolated 1D packed-bed sand prototype with axial solid nodes, quasi-steady air flow, reverse-flow discharge, wall losses, Ergun pressure drop and fan-power estimate; analytical limiting-case and convergence tests (experimental prototype only; see `docs/SAND_BATTERY_MODEL.md` and `docs/SAND_BATTERY_VALIDATION.md`)
- [x] Document sand-battery heating architectures (closed-loop hot air, embedded indirect tubes, protected direct elements, air channels and hybrid layouts) plus source-backed industrial heater families and catalogue fields (`docs/SAND_BATTERY_HEATING_ARCHITECTURES.md`)
- [x] Add source-linked SiC/tubular heater catalogue, cylindrical element surface-loading sizing, electric air-heater energy model and packed-bed coupling; add embedded tube-exchanger transient screening model with reverse flow, pressure loss and auxiliary power (`eso/sand_heating.py`)
- [x] Add protected direct-resistance channel model, element-bank sizing, optional supply voltage/phase/current metadata and side-by-side comparison of protected direct, hot-air and embedded-tube architectures
- [x] Add unit tests for heater sizing, power/temperature limits, hot-air coupling, tube charge/discharge and energy-balance closure (`tests/test_sand_heating.py`)
- [ ] Validate packed-bed sand model against digitized published or in-house quartz/sand-air experimental temperature traces; add temperature-dependent material properties and high-temperature effects before equipment sizing
- [ ] Integrate validated packed-bed model into whole-system dispatch through an explicit airflow/heater/heat-exchanger/blower adapter; retain lumped sand store for fast screening
- [ ] PCM enthalpy/phase-fraction model with material-specific curves
- [ ] Building thermal mass and envelope heat-loss model
- [ ] Hydronic circuits, emitters, fans, pumps, mixing valves and distribution losses
- [ ] Cooling and seasonal heat-rejection models

### Whole-system simulation

- [x] Separate electrical and thermal buses in the integrated dispatcher
- [x] Grid can supply electrical heating loads through heat pump/electric boiler
- [x] LPG boiler provides heat independently during a full electrical island
- [x] Grid import cap applies to ordinary electrical demand and electric heat sources together
- [x] Per-interval electrical, thermal and storage balance residuals
- [ ] Add fuel availability/outage schedules and minimum run/off times
- [ ] Add explicit heat-source staging, comfort/DHW priority and user-configurable dispatch modes
- [ ] Add timestamps, variable time steps and robust missing-data handling
- [ ] Add 15-minute and sub-hourly simulation support where device dynamics require it
- [ ] Multi-year correlated weather, load and renewable-resource chronology
- [ ] Component failure, maintenance and availability scenarios

## Phase 3 — Optimization, sizing and resilience

- [ ] Candidate generation and pruning for all enabled technologies
- [ ] Size PV, inverter, wind, micro-hydro, battery, thermal storage, heat pump and boiler capacities
- [ ] Respect physical power, energy, temperature, space, fuel, noise, grid and installation constraints
- [ ] Add operating-cost, CAPEX, OPEX, replacement and lifecycle-cost models
- [ ] Multi-objective Pareto front: cost, emissions, self-consumption, autonomy and resilience
- [ ] Sensitivity analysis for energy prices, weather years, equipment costs and uncertain performance
- [ ] Uncertainty bands and confidence grades; no false precision
- [ ] Compare grid-connected, backup-capable, islandable and fully off-grid designs
- [ ] Dedicated off-grid / 100% renewable mode
- [ ] 3/7/14/30-day and custom outage stress tests
- [ ] Report annual renewable share, annual self-sufficiency, hourly autonomy and critical-load autonomy separately
- [ ] Report fuel dependence, required fuel reserve and delivery constraints
- [ ] Load shedding hierarchy and critical-load schedules
- [ ] Seasonal storage evaluation without virtual transfer of summer exports into winter
- [ ] Explain infeasibility and exact unmet-load periods
- [ ] Validate optimization against hand-calculated small cases and reference solvers
- [ ] Consider PyPSA or another solver only behind a stable adapter and after licence/packaging review

## Phase 4 — Equipment catalog and compatibility graph

- [x] Initial generic thermal archetype catalog
- [x] Initial generation archetypes for PV, wind and micro-hydro
- [ ] Add machine-readable schemas and catalog validation tests
- [ ] Product records: manufacturer, model, datasheet URL, date, geography and provenance
- [ ] Separate generic archetypes from real manufacturer records
- [ ] Typed ports for AC/DC electricity, water, air, brine, heat and fuels
- [ ] Validate carrier, direction, temperature, pressure, flow and power compatibility
- [ ] Graph validation before simulation (e.g. air-to-air heat pump cannot directly feed hydronic floor heating)
- [ ] Custom user-defined equipment with explicit parameter source and confidence
- [ ] Import/export catalog data in documented formats

## Phase 5 — Smart building automation and energy management (HEMS/BEMS)

- [x] Vendor-neutral automation concept and safety boundaries
- [x] Initial automation planner for Loxone, Siemens LOGO!/S7, Home Assistant, generic PLC/EMS and no automation
- [x] Specification for Czech low/high distribution tariff (NT/VT) and separate supplier commodity-price modelling
- [ ] Detailed Loxone architecture, Miniserver/extensions, supported integrations and I/O sizing
- [ ] Siemens LOGO! architecture for compact installations; S7 architecture where complexity requires it
- [ ] Home Assistant architecture, MQTT/Modbus integration, entity/point list and limitations
- [ ] Generic PLC/BMS/EMS adapters: Modbus TCP/RTU, MQTT, BACnet/IP, OPC UA and documented local APIs
- [ ] Device compatibility registry with exact model, firmware, protocol, register map and read/write support
- [ ] Read-only monitoring of electricity, heat, water, gas, generation, battery and tariff state
- [ ] HDO/NT/VT input using real meter/HDO state or verified distributor source; manual schedule only as labelled fallback
- [ ] Supplier pricing: fixed, VT/NT, time-of-use and dynamic hourly/quarter-hourly price feeds
- [ ] Full bill model: commodity, distribution, regulated charges, taxes, VAT, fixed fees, export compensation and negative prices
- [ ] Forecast-aware day-ahead schedules and intraday re-optimization
- [ ] Flexible-load scheduling: DHW, buffer tank, heat pump, EV, appliances, pool and workshop loads
- [ ] Battery dispatch based on price spread, round-trip losses, degradation cost, reserve and resilience value
- [ ] Building efficiency controls: room zones, heating curves, shading, ventilation/recovery, cooling, occupancy and standby reduction
- [ ] Main-breaker/import peak limiting and load shedding with critical-load priorities
- [ ] User-selectable modes: comfort-first, cost-first, self-consumption, reserve, low-carbon, peak-limit and off-grid resilience
- [ ] Manual override, local fallback schedules and communications-loss behavior
- [ ] Controller/module selection, I/O sizing, topology, point list, state diagrams and sequence-of-operation reports
- [ ] Compare simulated energy savings with measured consumption and actual bills
- [ ] Cybersecurity segmentation and least-privilege control access
- [ ] Safety protections remain independent and local; no automatic deployment of safety-critical PLC logic

## Phase 6 — User interface, reports and desktop application

- [x] Initial Streamlit configurator and Storage Laboratory prototype
- [ ] Complete project wizard and technology selection interface
- [ ] Visual system topology/compatibility editor
- [ ] Scenario comparison, charts, uncertainty and explainability
- [ ] Technical report: assumptions, sizing, energy balances, equipment and warnings
- [ ] Financial report: CAPEX/OPEX, replacement, tariffs and sensitivity
- [ ] Automation report and I/O list
- [ ] Czech and English localization, units and accessibility
- [ ] Decide final desktop GUI (evaluate PySide6 or other suitable option; see `docs/WINDOWS_PACKAGING_SPIKE.md`)
- [ ] Windows packaging spike with bundled interpreter and offline core (PySide6 6.12.1 + PyInstaller 6.22.3 one-folder POC workflow added; first Windows run pending)
- [ ] Clean Windows VM install/uninstall and offline tests
- [ ] Measure installer size, cold start, memory and runtime
- [ ] Code signing, SmartScreen reputation and reproducible build process
- [ ] Keep external reference engines and developer-only dependencies out of the end-user installer
- [ ] User-friendly logs, diagnostics, project backup and schema migration

## Phase 7 — Quality, security, release and sustainability

- [x] CI for tests and lint
- [ ] Expand test matrix across supported Python and Windows versions
- [ ] Property-based/randomized and boundary-condition tests
- [ ] Coverage gates and mutation testing for core accounting
- [ ] Reference/golden fixture regression suite
- [ ] Dependency and licence audit, SBOM and THIRD_PARTY_NOTICES
- [ ] Reproducible release builds and checksums
- [ ] Security review of file imports, project files and update mechanism
- [ ] Documentation, examples, tutorials and contribution guide
- [ ] Public beta only after reference validation and installer testing
- [ ] Stable 1.0 release only after acceptance criteria are met
- [ ] Free open-source core; optional donations, sponsorship, paid support and custom integration work

## Current completed implementation slice

The current branch contains:

- `eso/contracts.py`: shared balance residual helper, contract version 1.0.0.
- `eso/storage.py`: baseline AC-side battery and lumped sand-store models with per-step storage residuals.
- `eso/battery_lifecycle.py`: parameterized battery thermal state, temperature-based power derating, cycle/calendar capacity fade, EFC accounting and end-of-life lockout; all product-dependent coefficients are explicit inputs.
- `docs/ELECTRICAL_BATTERY_MODEL_CZ.md`: Czech equations, unit boundaries, assumptions, validation gates and known limitations for the electrical battery model.
- `tests/test_battery_lifecycle.py`: analytical and boundary tests for AC/DC energy balance, thermal balance, derating, Arrhenius ageing and end-of-life behavior.
- `eso/advanced_storage.py`: single-node water-tank model with storage residuals and loss cap.
- `eso/thermal.py`: heat-pump COP map, electric boiler and LPG boiler screening models.
- `eso/wind.py`: wind turbine power-curve screening simulator.
- `eso/pvgis.py`: offline PVGIS 6 TMY parser with separate source and synthetic timestamps.
- `eso/pv.py`: first fixed-plane pvlib PVWatts model with signed irradiance-offset handling.
- `integrations/sam/compare_pvlib_sam.py` and `integrations/sam/PVLIB_SAM_COMPARISON_RESULTS.md`: Windows PySAM cross-engine diagnostic and recorded results.
- `data/reference/pvgis_tmy_prostejov_2026-12-05/` and `data/reference/pvgis_tmy_prostejov_era5_2026-12-05/`: archived SARAH-3 and ERA5 8,760-hour PVGIS 6 TMY responses with SHA-256 manifests.
- `eso/system.py`: integrated PV/wind interval inputs, electrical loads, battery, grid/outage, thermal stores, heat pump, electric boiler, LPG boiler and per-bus/per-store diagnostics.
- `tests/test_pv.py`: PVWatts integration test against the archived ERA5 TMY.
- `tests/test_contracts.py`, `tests/test_storage.py`, `tests/test_system_advanced.py`, `tests/test_system_integration.py`, `tests/test_thermal.py`, `tests/test_wind.py`.
- `docs/MODEL_CONTRACT.md`, `docs/INTEGRATED_DISPATCH_MODEL.md` and component-specific documentation.

This implementation slice is experimental. It has an offline timestamp-aware PVGIS TMY parser and a first PVWatts screening model, but it does not yet include a production weather-ingestion/forecast service, multi-year resource adapters, independent PV validation, stratified tanks, full building heat-loss, lifecycle optimization or a downloadable Windows application.

## Release acceptance gates

A public desktop release is not ready until all of these are true:

1. All supported component models have documented units, input validation, balance diagnostics and analytical tests.
2. PV, wind and heat-pump results are compared against independent, pinned reference data with declared tolerances.
3. Water storage is validated against analytical cases and an independent stratified-tank reference.
4. Battery efficiency/ageing assumptions are independently validated against product/reference data.
5. Chronological multi-year and outage simulations report autonomy and unmet loads without annual-netting shortcuts.
6. Optimizer results are reproducible, explainable and uncertainty-aware.
7. Windows installer works offline on a clean machine without a user-installed Python runtime.
8. Licences, dependencies, SBOM, safety boundaries and limitations are documented.

## Scope exclusions

Hydrogen, oil-fired/heating-oil boilers, solar-thermal collectors, gas/biogas cogeneration and domestic biogas production remain excluded unless the project owner explicitly changes the scope.

## SANDTHERM-inspired vendor-neutral thermal plant requirements
The competitive benchmark is documented in [`docs/SAND_THERM_COMPETITIVE_BENCHMARK.md`](SAND_THERM_COMPETITIVE_BENCHMARK.md), with versioned M4/M5 source records in [`data/reference/thermal_storage/sandtherm_benchmarks.json`](../data/reference/thermal_storage/sandtherm_benchmarks.json). Adopt general functions, not proprietary construction or unverified vendor claims.

- [ ] Keep M4 and M5 as separate `manufacturer_claim` configurations; preserve conflicts (4 vs 5.5 MWh, silica vs proprietary mineral mix, 420 vs 380 °C, 11/12 kW discharge).
- [ ] Add vendor-neutral multi-module thermal plant schema with independent module states and shared auxiliary equipment.
- [ ] Add charging sources: PV surplus, grid tariff (NT/VT, time-of-use, dynamic) and measured recoverable waste heat.
- [ ] Add heat delivery chain: storage → heat-transfer circuit → heat exchanger → hydraulically separated heating/DHW/process loop.
- [ ] Model discharge power as a function of storage temperature, return temperature, flow, heat-exchanger approach and auxiliary limits.
- [ ] Include fan/pump electricity, pressure losses, module sequencing, partial-load behaviour and standby losses in plant-level energy balance.
- [ ] Add predictive supervisory dispatch using PV, heat-demand, weather and price forecasts; begin with transparent rules / rolling-horizon optimisation, not unvalidated AI.
- [ ] Define read-only telemetry contract for temperatures, flow, differential pressure, heater power, auxiliary power, actuator state and sensor quality.
- [ ] Add Modbus TCP and OPC UA gateways only after simulation data contract is stable; later map to Home Assistant, Loxone and Siemens LOGO!/PLC ecosystems.
- [ ] Add lifecycle monitoring: operating hours, cycles, pressure-drop trend, thermal-gradient alarms, sensor plausibility and maintenance flags.
- [ ] Add useful-heat economics: subsystem CAPEX, charging cost by source/tariff, auxiliary electricity, useful heat, backup fuel, maintenance, NPV and LCOS.
- [ ] Keep detailed packed-bed simulation separate from fast chronological dispatch; after validation export a versioned reduced-order performance map into dispatch.
- [ ] Do not use marketing claims as default model inputs; require configuration-specific provenance and uncertainty.
- [ ] Do not mark the benchmark as independently validated without time-series measurements and a declared test boundary.

