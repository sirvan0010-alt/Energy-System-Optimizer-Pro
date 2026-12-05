# Energy System Optimizer Pro

**Český přehled projektu:** [README_CS.md](README_CS.md)

**Open-source, vendor-neutral design and optimization platform for residential and small-scale energy systems.**

The project helps each user configure a home, cottage, workshop, small business or off-grid site, select which technologies should be considered, and compare technically feasible energy-system designs.

The user chooses the technologies and constraints for each property. The software does not force a fixed package or manufacturer. Users can:
- let the optimizer consider all enabled technology families;
- include, prefer, constrain, mark as existing or exclude individual technologies;
- choose preferred manufacturers or remain vendor-neutral;
- set investment, operating-cost, resilience and self-sufficiency objectives;
- choose grid-connected, backup-capable, islandable or fully off-grid operation;
- choose an automation ecosystem (Loxone, Siemens LOGO!/PLC, Home Assistant, other PLC/EMS, or none);
- compare alternatives and inspect the assumptions behind every result.

## Location-aware by design

The user enters an address, selects a map point or enters coordinates. The application displays the candidate location and asks the user to confirm or adjust the pin before retrieving local resource data. It does **not** silently use device GPS.

Confirmed location drives the climate/resource assessment: solar irradiation, temperature, wind screening, time zone and elevation. Hydropower is considered only when actual flow, head, seasonal availability and environmental/legal constraints are supplied or supported by authoritative data. Roof orientation, tilt, shading, terrain and turbine hub height remain separate inputs; an address alone cannot determine installable potential.

## 100% renewable and off-grid design

A dedicated mode will evaluate fully off-grid and 100% renewable operational-energy scenarios. The user chooses whether the optimizer may consider PV, wind, micro-hydro, sustainable solid biomass, LFP/Li-ion and other batteries, hot-water tanks, sand/high-temperature storage, heat pumps, EV flexibility and other validated technologies. Hydrogen, oil-fired boilers, solar-thermal collectors and cogeneration (including biogas CHP) are out of scope.

The engine must size the combination and test chronological multi-year weather, winter low-resource periods, storage limits, equipment outages and user-selected resilience periods. It must distinguish annual renewable share, annual self-sufficiency, hourly autonomy, critical-load autonomy, outage endurance and dependence on delivered fuels. Annual exports cannot be treated as if they were physically stored for winter.

## Project status

**Early development / experimental simulation stage.** The Streamlit configurator and annual screening engine remain the main project workflow. A separate **Storage Laboratory** page now exposes water-tank sizing and a single-node hourly temperature simulation, sand thermal-capacity sizing and illustrative battery-chemistry presets. The Python library also contains experimental chronological battery and sand storage, a single-node hot-water tank, wind power-curve generation, heat-pump/electric-boiler/LPG screening models, an offline PVGIS 6 parser with archived SARAH-3/ERA5 TMY fixtures, a first fixed-plane pvlib 0.16.1 PVWatts generation simulator and an integrated PV+wind/battery/grid/thermal dispatch with separate electrical and thermal balance diagnostics. The integrated dispatcher is a library API, not yet connected to the main project configurator. These models are experimental screening models. The PVWatts simulator has an ERA5 full-year integration test, but its independent SAM comparison, shading model and product-specific validation remain pending. This is not a certified engineering design tool.

## Core principles

1. **User-controlled scope:** every technology is optional and configurable per project.
2. **Vendor neutrality:** manufacturer-specific equipment is an optional catalog layer, not a requirement.
3. **Explainability:** expose assumptions, constraints, energy balances and reasons for rejecting options.
4. **Physics before marketing:** model seasonal performance, losses, degradation, temperature dependence and equipment limits.
5. **Whole-system thinking:** electricity, heat, mobility, storage, grid connection and controls are evaluated together.
6. **Location-aware evidence:** resource datasets include source, coverage, resolution, date, units and uncertainty.
7. **Safety by design:** optimization is supervisory; protective functions and equipment interlocks remain in certified local controllers.
8. **Open and reproducible:** documented inputs, versioned scenarios, tests and reproducible results.

## Planned technology coverage

- Generation: PV, small wind, micro-hydro where a real resource exists, sustainable biomass heat and grid import/export. Cogeneration and solar-thermal collectors are out of scope.
- Electrical storage: LFP/Li-ion, sodium-ion and other technologies when validated data is available.
- Thermal storage: hot-water tanks, building thermal mass, phase-change storage and high-temperature/sand storage.
- Long-duration storage: seasonal thermal storage and other validated options with all conversion losses represented.
- Heating/cooling: air-, ground- and water-source heat pumps, boilers, direct electric heating, biomass and hybrid systems.
- Mobility: EV charging, flexible charging and V2H/V2G where the vehicle, charger and local rules support it.
- Automation: Loxone, Siemens LOGO!/S7 and other PLCs, Home Assistant, Modbus, MQTT and vendor APIs.

A technology being listed does not mean it is automatically suitable or commercially available in every country. The model must distinguish validated, estimated and user-supplied data.

## Architecture

- **Configurator/UI:** guided project setup; every technology family can be enabled, disabled, constrained or left to automatic selection.
- **Location/resource layer:** confirmed user location, climate and resource adapters, site constraints and provenance.
- **Domain models:** technology-specific performance, costs, operating limits and degradation.
- **Time-series engine:** weather, load, generation, storage and dispatch simulation.
- **Optimizer:** multi-objective sizing and operation; compare cost, autonomy, resilience and emissions.
- **Catalog:** versioned technology records with source, date, geography and confidence.
- **PV simulation:** fixed-plane pvlib 0.16.1 PVWatts simulator with Hay-Davies/SAPM defaults and selectable Perez/NOCT-SAM comparison models. A Windows PySAM comparison on the same ERA5 TMY reduced the annual AC difference to about 1.99%; this remains a cross-engine diagnostic, not independent validation. [Comparison results](integrations/sam/PVLIB_SAM_COMPARISON_RESULTS.md).
- **Weather benchmark:** archived official PVGIS 6 TMY data for a documented Prostějov reference point using both SARAH-3 and explicit ERA5 irradiance sources; the offline parser preserves source-year timestamps, signed irradiance offsets, null-sample quality flags and a separate continuous simulation chronology.
- **Smart building / HEMS planner:** Loxone, Siemens LOGO!/S7, Home Assistant and generic PLC/EMS options; Czech NT/VT (HDO) and supplier price modelling; schedules for heat, DHW, batteries, EVs and flexible loads; building comfort, ventilation, shading, peak limiting and safe fallback recommendations.
- **Reports:** comparison of scenarios, bills of materials, assumptions, energy balances and limitations.

The first prototype uses Python and deliberately transparent calculations. PyPSA, pvlib and other specialist libraries can be integrated behind stable interfaces after their suitability and licensing are verified.

## Documentation

- [Product vision and user experience](docs/PRODUCT_VISION.md)
- [Location-based resource assessment](docs/LOCATION_RESOURCE_ASSESSMENT.md)
- [Off-grid and 100% renewable independence](docs/OFFGRID_INDEPENDENCE.md)
- [Roadmap](docs/ROADMAP.md)
- [Technology catalog data policy](docs/TECHNOLOGY_CATALOG.md)
- [Thermal technology and component catalog](docs/THERMAL_TECHNOLOGY_CATALOG.md)
- [Wind generation model and simulator](docs/WIND_GENERATION_MODEL.md)
- [Shared simulation model contract](docs/MODEL_CONTRACT.md)
- [Integrated electrical and thermal dispatch](docs/INTEGRATED_DISPATCH_MODEL.md)
- [Automation planner](docs/AUTOMATION_PLANNER.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Getting started (developer prototype)](docs/GETTING_STARTED.md)
- Storage Laboratory: open the **Laboratoř akumulace energie** page in the Streamlit navigation.
- [Desktop distribution and dependency-free release strategy](docs/DISTRIBUTION.md)

## Quick start

See [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md). In brief:

- Install: `pip install -e ".[dev]"`
- Test: `pytest`
- Run UI: `streamlit run app/Home.py`

## Current prototype limitations

The main Streamlit project screen still reports an annual screening balance. The separate Storage Laboratory connects selected tank-sizing, single-node water-temperature simulation, sand-sizing and battery-preset functions to a basic UI; it is not yet a full project-level chronological simulator. The integrated dispatch remains an experimental library API. It supports PV and wind interval-energy profiles, battery, grid/outage dispatch, heat pump, electric boiler, LPG boiler and lumped water/sand stores; it does not yet include timestamp-aware weather, PV resource ingestion or detailed building/hydraulic models. The finite size search is a transparent candidate grid search, not a global optimizer or lifecycle financial model. Location-based weather ingestion, PV generation modelling, heat-pump sizing, multi-year off-grid validation, manufacturer-specific battery ageing, detailed sand thermal gradients, detailed tank stratification and hydraulic engineering and deployable automation remain unimplemented. Generic defaults are illustrative only.

## Disclaimer

This software is for preliminary analysis and education. It does not replace a building heat-loss calculation, electrical design, fire-safety assessment, grid-connection approval, structural assessment, hydrological survey, planning permission, certified protection design or commissioning by qualified professionals. Never use an optimizer output as the sole basis for electrical protection settings or safety-critical control.

## License

MIT. See [LICENSE](LICENSE).
