# Product vision and user experience

## Purpose

Create a public, vendor-neutral tool that lets a non-specialist configure an energy system for their own property and understand the technical and economic consequences. The user chooses the scope; the software does not impose a fixed package.

## User-controlled technology selection

For every technology family, the project configuration supports four states:

- **Auto:** consider the technology if the site, constraints and data make it plausible.
- **Include / prefer:** include it in the candidate search, subject to physical feasibility. The user may choose whether this means mandatory or preferred.
- **Exclude:** do not include it in candidate solutions.
- **Existing:** model an already-installed asset with its remaining life and operating constraints.

This applies independently to PV, solar thermal, wind, micro-hydro, heat pumps, boilers, biomass, direct electric heating, LFP/Li-ion and other batteries, hot-water tanks, sand/high-temperature storage, hydrogen, EV smart charging and V2H/V2G.

Users can also specify:
- manufacturer preference or vendor-neutral selection;
- minimum/maximum capacity and budget;
- grid-connected, backup-capable, hybrid or fully off-grid operation;
- desired self-sufficiency, resilience, lifecycle cost and emissions;
- existing equipment to retain;
- preferred automation: Loxone, Siemens LOGO!/S7, Home Assistant, other PLC/EMS or none.

No technology should be silently assumed to be installed. Every recommendation must identify whether it was selected, merely considered, unavailable due to missing data, or rejected with an explanation.

## Location-aware project wizard

Location is required for resource-dependent calculations. The user can enter an address, choose a map pin, or enter coordinates manually. The app geocodes and displays the candidate location, then asks the user to confirm or move the pin to the actual property. It must not silently use device GPS.

After confirmation, the app retrieves or imports local climate/resource data: solar irradiation, temperature, wind and (only when applicable) hydrology. Roof geometry, shading, terrain, turbine hub height, measured water flow/head and local constraints are collected separately because an address alone cannot establish installable potential.

All datasets must carry provider, source URL, date, spatial/temporal resolution, coverage period, units, uncertainty and license metadata. Support offline user-supplied weather files. See [LOCATION_RESOURCE_ASSESSMENT.md](LOCATION_RESOURCE_ASSESSMENT.md).

## Guided workflow

1. Property and location: building type, confirmed map pin, country, roof/land, shading and local constraints.
2. Building demand: measured electricity, heat-loss calculation, DHW, cooling and occupancy schedules.
3. Mobility: EV mileage, charging windows, charger power and verified V2H/V2G capability.
4. Existing infrastructure: grid connection, breaker, tariff, existing heating and equipment.
5. Technology choices: independent Auto / Include / Exclude / Existing selection for each family.
6. Operating mode: grid-connected, backup-capable, islandable or fully off-grid.
7. Objectives: lowest lifecycle cost, self-sufficiency, resilience, emissions or a weighted compromise.
8. Results: ranked feasible scenarios, energy balances, seasonal plots, costs, assumptions, equipment shortlist and automation concept.

The interface must progressively disclose advanced settings. A homeowner should be able to complete a basic project without understanding COP curves, battery C-rates or Modbus registers. Advanced users must be able to override defaults.

## 100% renewable / off-grid design

A dedicated off-grid mode must explore combinations of solar, wind, micro-hydro (only with a verified resource), sustainable biomass/biogas (with explicit feedstock replenishment), electrical batteries, thermal stores, hydrogen and other validated technologies.

The user can let the optimizer search all eligible technologies, constrain the search to selected families, require/prefer a technology, or exclude it. It must size equipment quantities and capacities and compare lifecycle cost, land/roof footprint, autonomy and resilience.

Do not equate annual net energy balance with independence. The engine must use chronological multi-year weather and load simulation, test winter low-resource periods, show imports and unmet load, and report outage endurance. “100%” must be split into annual renewable share, annual self-sufficiency, chronological autonomy, critical-load autonomy, outage endurance and imported-fuel dependence. See [OFFGRID_INDEPENDENCE.md](OFFGRID_INDEPENDENCE.md).

## Outputs

- candidate system architecture and capacities;
- hourly energy balance and seasonal mismatch;
- grid import/export, fuel imports and curtailment;
- storage state of charge and thermal state;
- peak power and backup duration;
- lifecycle cost, replacements and sensitivity ranges;
- reasons for including/excluding technologies;
- preliminary automation topology, interface matrix and I/O point list;
- source provenance, confidence, missing measurements and exportable project file/report.

## Trust and transparency

Every catalog value must carry a source, date, geography, unit and confidence label. User assumptions must be distinguishable from measured values and manufacturer specifications. Missing data must never be disguised as a precise result.
