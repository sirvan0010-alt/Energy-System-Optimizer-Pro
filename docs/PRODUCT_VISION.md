# Product vision and user experience

## Purpose

Create a public, vendor-neutral tool that lets a non-specialist configure an energy system for their own property and understand the technical and economic consequences. The user chooses the scope; the software does not impose a fixed package.

## User-controlled technology selection

For every technology family, the project configuration supports three states:

- **Auto:** consider the technology if the site, constraints and data make it plausible.
- **Include:** evaluate it as a required/preferred option, while still reporting infeasibility.
- **Exclude:** do not include it in candidate solutions.

This applies independently to PV, wind, micro-hydro, heat pumps, boilers, biomass, direct electric heating, LFP/Li-ion and other batteries, hot-water tanks, sand/high-temperature storage, hydrogen, EV smart charging and V2H/V2G.

Users can also specify:
- manufacturer preference or vendor-neutral selection;
- minimum/maximum capacity and budget;
- grid-connected, backup-capable or off-grid operation;
- desired self-sufficiency, resilience, lifecycle cost and emissions;
- existing equipment to retain;
- preferred automation: Loxone, Siemens LOGO!/S7, Home Assistant, other PLC/EMS or none.

No technology should be silently assumed to be installed. Every recommendation must identify whether it was selected, merely considered, unavailable due to missing data, or rejected with an explanation.

## Guided workflow

1. Property and location: building type, country, coordinates or address entered by the user, roof/land, shading and local constraints.
2. Building demand: measured electricity, heat-loss calculation, DHW, cooling and occupancy schedules.
3. Mobility: EV mileage, charging windows, charger power and verified V2H/V2G capability.
4. Existing infrastructure: grid connection, breaker, tariff, existing heating and equipment.
5. Technology choices: independent Auto / Include / Exclude selection for each family.
6. Objectives: lowest lifecycle cost, self-sufficiency, resilience, emissions or a weighted compromise.
7. Results: ranked feasible scenarios, energy balances, seasonal plots, costs, assumptions, equipment shortlist and automation concept.

The interface must progressively disclose advanced settings. A homeowner should be able to complete a basic project without understanding COP curves, battery C-rates or Modbus registers. Advanced users must be able to override defaults.

## Outputs

- candidate system architecture and capacities;
- hourly energy balance and seasonal mismatch;
- grid import/export and curtailment;
- storage state of charge and thermal state;
- peak power and backup duration;
- lifecycle cost, replacements and sensitivity ranges;
- reasons for including/excluding technologies;
- preliminary automation topology, interface matrix and I/O point list;
- exportable project file and report.

## Trust and transparency

Every catalog value must carry a source, date, geography, unit and confidence label. User assumptions must be distinguishable from measured values and manufacturer specifications. Missing data must never be disguised as a precise result.
