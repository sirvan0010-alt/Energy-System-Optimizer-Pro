# Energy System Optimizer Pro

**Open-source, vendor-neutral design and optimization platform for residential and small-scale energy systems.**

The project helps each user configure a home, cottage, workshop, small business or off-grid site, select which technologies should be considered, and compare technically feasible energy-system designs.

It is not a sales configurator for one manufacturer and it does not force a fixed technology stack. Users can:
- let the optimizer consider all enabled technology families;
- explicitly include, exclude or constrain individual technologies;
- choose preferred manufacturers or remain vendor-neutral;
- set investment, operating-cost, resilience and self-sufficiency objectives;
- choose an automation ecosystem (Loxone, Siemens LOGO!/PLC, Home Assistant, other PLC/EMS, or none);
- compare alternatives and inspect the assumptions behind every result.

## Project status

**Early development / foundation stage.** A first runnable Streamlit configurator and transparent annual screening engine are available. This is not yet a full chronological optimizer or a certified engineering design tool. Read the limitations displayed by the application and in the documentation.

## Core principles

1. **User-controlled scope:** every technology is optional and configurable per project.
2. **Vendor neutrality:** manufacturer-specific equipment is an optional catalog layer, not a requirement.
3. **Explainability:** expose assumptions, constraints, energy balances and reasons for rejecting options.
4. **Physics before marketing:** model seasonal performance, losses, degradation, temperature dependence and equipment limits.
5. **Whole-system thinking:** electricity, heat, mobility, storage, grid connection and controls are evaluated together.
6. **Safety by design:** optimization is supervisory; protective functions and equipment interlocks remain in certified local controllers.
7. **Open and reproducible:** documented inputs, versioned scenarios, tests and reproducible results.

## Planned technology coverage

- Generation: PV, small wind, micro-hydro where a real resource exists, CHP and grid import/export.
- Electrical storage: LFP/Li-ion, sodium-ion and other technologies when validated data is available.
- Thermal storage: hot-water tanks, building thermal mass, phase-change storage and high-temperature/sand storage.
- Heating/cooling: air-, ground- and water-source heat pumps, boilers, direct electric heating, biomass and hybrid systems.
- Mobility: EV charging, flexible charging and V2H/V2G where the vehicle, charger and local rules support it.
- Automation: Loxone, Siemens LOGO!/S7 and other PLCs, Home Assistant, Modbus, MQTT and vendor APIs.

A technology being listed does not mean it is automatically suitable or commercially available in every country. The model must distinguish validated, estimated and user-supplied data.

## Architecture

- **Configurator/UI:** guided project setup; every technology family can be enabled, disabled, constrained or left to automatic selection.
- **Domain models:** technology-specific performance, costs, operating limits and degradation.
- **Time-series engine:** weather, load, generation, storage and dispatch simulation.
- **Optimizer:** multi-objective sizing and operation; compare cost, autonomy, resilience and emissions.
- **Catalog:** versioned technology records with source, date, geography and confidence.
- **Automation planner:** control topology, interfaces, points list, operating modes and safe fallback recommendations.
- **Reports:** comparison of scenarios, bills of materials, assumptions, energy balances and limitations.

The first prototype uses Python and deliberately transparent calculations. PyPSA, pvlib and other specialist libraries can be integrated behind stable interfaces after their suitability and licensing are verified.

## Quick start

See [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md). In brief:

- Install: `pip install -e ".[dev]"`
- Test: `pytest`
- Run UI: `streamlit run app/Home.py`

## Current prototype limitations

The current calculation is an annual screening balance, not an hourly simulation. It does not yet optimize equipment sizes, calculate battery dispatch, model wind generation, size heat pumps from design heat loss, calculate outage autonomy or produce deployable automation logic. Generic defaults are illustrative only.

## Disclaimer

This software is for preliminary analysis and education. It does not replace a building heat-loss calculation, electrical design, fire-safety assessment, grid-connection approval, structural assessment, certified protection design or commissioning by qualified professionals. Never use an optimizer output as the sole basis for electrical protection settings or safety-critical control.

## License

MIT. See [LICENSE](LICENSE).
