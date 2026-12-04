# Roadmap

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
- [ ] Wind screening data and explicit on-site measurement workflow
- [ ] Hydrology inputs: measured flow, head, seasonal variation and ecological flow
- [ ] Measured load profiles and import formats (CSV)
- [ ] Building heat-loss input separated from annual heat demand
- [ ] Tariffs, grid limits, export limits and connection phase/current
- [ ] Versioned project JSON schema and validation

## Phase 2 — Chronological simulation
- [ ] Hourly PV generation with orientation, tilt and shading
- [ ] Wind power curve and site wind data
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
