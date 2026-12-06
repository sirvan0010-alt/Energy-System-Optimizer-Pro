# Software architecture

## Design

Use a modular monolith first. Keep stable domain interfaces so specialist engines can be added without coupling the user interface to a particular solver.

### Layers

1. **Presentation:** Streamlit prototype; later web frontend.
2. **Application services:** project validation, scenario orchestration, reports.
3. **Domain:** technology models, constraints, tariffs, building demand, automation interfaces.
4. **Simulation:** time-series weather/load/generation/storage dispatch.
5. **Optimization:** candidate generation and multi-objective solver.
6. **Catalog/adapters:** external datasets, manufacturer products, weather providers and automation platforms.

## Key domain objects

- Project: property, location, building, demand, grid, mobility and constraints.
- TechnologySelection: independent Auto / Include / Exclude state for each technology.
- TechnologySpec: physical parameters, performance curves, limits, costs, degradation and provenance.
- Scenario: selected assets, sizes, operating strategy and solver status.
- TimeSeries: timestamped weather, demand, generation, prices and equipment state.
- AutomationPlan: platform, protocol, device endpoints, I/O points, control modes and fail-safe behavior.

## Solver strategy

Start with transparent screening calculations. Add chronological simulation before claiming self-consumption, autonomy or resilience. The selected candidate backend is oemof.solph + HiGHS behind `eso.optimization.oemof_adapter`; the adapter is being integrated incrementally and is not yet a complete household optimizer. Keep specialist physics (pvlib for PV, product-specific heat-pump maps, wind power curves, battery ageing, water and sand thermal models) in ESO. The optimizer proposes dispatch; ESO must replay it through physical models and reject infeasible plans.

A credible full-year model should support at least hourly resolution (8,760 steps for a non-leap year), with sub-hourly resolution for control/power peaks where data supports it. Multi-year weather and degradation analysis should follow.

## Automation boundary

The optimizer creates a supervisory strategy and an integration specification. It must not directly generate or deploy safety-critical PLC logic without engineering review. Protective trips, anti-islanding, over-temperature protection, pressure/flow interlocks, battery BMS limits and electrical protection remain in certified equipment and reviewed local control logic.

## Data quality

Every parameter should include:
- value and unit;
- source URL or user provenance;
- date and geography;
- confidence class: measured, manufacturer, official dataset, literature, estimated;
- uncertainty range where material.

## Current prototype limitations

The current prototype contains chronological hourly simulation modules and an oemof/HiGHS dispatch adapter for PV, grid, electrical load, heat pump, an optional temperature-/ageing-aware electrical battery and an optional multi-node stratified water tank. The tank can be charged by any number of AC_GRID and DC_PV resistance heaters at explicitly selected vertical nodes. AC heaters use the shared AC bus (PV after inverter and grid); DC heaters use a separate DC-PV bus and cannot feed AC loads. Hourly import prices support low/high tariffs and dynamic prices. Each tank schedule, including electric-heater heat injection, is replayed through ESO's stratified physical model and rejected if temperatures, charge acceptance, discharge delivery or energy balances disagree. The AC and DC PV availability profiles must represent disjoint portions of generation to prevent double counting. The DC profile is specified at the DC heater branch input; MPPT/controller and cable losses must be accounted for by the supplied profile or explicit efficiency. This remains a dispatch model, not an electrical design or certified safety controller. It is not yet a complete household orchestrator: joint sizing, equipment selection, export/tariff optimization, dynamic building coupling, EV, sand-storage integration, multi-year replacement economics and detailed PV string/MPPT coupling remain incomplete.
