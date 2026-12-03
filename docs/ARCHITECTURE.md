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

Start with transparent screening calculations. Add chronological simulation before claiming self-consumption, autonomy or resilience. Use PyPSA or another suitable optimization backend behind an adapter after a proof-of-concept and license review. Specialist models (pvlib for PV, heat-pump performance maps, wind power curves) remain separate modules.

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

The current engine is annual and deliberately simple. It does not yet perform chronological dispatch, sizing optimization, equipment selection, tariff optimization or electrical design.
