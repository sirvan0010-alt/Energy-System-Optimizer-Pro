# Integrated electrical and thermal dispatch model

**Implementation:** `eso/system.py`, `eso/thermal.py`  
**Maturity:** deterministic screening model; not a validated plant design

## Scope

The chronological dispatcher couples:

- PV electrical generation profile supplied by the caller;
- wind electrical generation profile, e.g. `WindSimulation.hours[*].generated_energy_kwh`;
- ordinary electrical demand;
- an AC-coupled battery with charge/discharge efficiency, SOC and power limits;
- grid availability and an optional import-power limit;
- water and sand thermal stores with finite capacity, charge/discharge power and standing losses;
- an air-source heat-pump screening model;
- an electric resistance boiler;
- an LPG boiler.

Hydrogen, oil-fired boilers, solar-thermal collectors, gas/biogas cogeneration and domestic biogas production are intentionally excluded. LPG remains available.

## Separate carrier buses

Electrical quantities use kWh_e / kW_e. Useful heat uses kWh_th / kW_th. LPG input is reported as kWh on a lower-heating-value (LHV) basis. The dispatcher does not add electrical and thermal kWh as if they were interchangeable.

### Electrical bus

For each interval:

`PV + wind + grid import + battery discharge`

equals:

`served electrical load + heat-pump input + electric-boiler input
+ thermal-store heater input + battery charge + grid export + curtailment`

The electrical residual is exposed per interval and as a maximum absolute value over the run. Battery conversion losses are separately accounted for in the battery state balance.

### Thermal bus

For each interval:

`useful heat from heat pump/electric boiler/LPG + thermal-store discharge`

equals:

`served heat demand`

Unmet heat is reported separately. Each thermal store has its own balance:

`thermal charge - thermal discharge - standing losses - storage change = 0`

Heat-pump ambient heat and boiler conversion losses are reported separately so cross-carrier conversion is visible rather than hidden.

## Dispatch order

1. Serve ordinary electrical demand from PV+wind, then battery, then grid.
2. Apply thermal-store standing losses and discharge water then sand to meet heat demand.
3. Dispatch enabled thermal sources in `thermal_source_order`, defaulting to heat pump, electric boiler, then LPG boiler.
4. Electric heat sources draw electricity from remaining PV/wind, battery, then available grid capacity.
5. If renewable electricity remains after demand, charge the water store then sand store through resistance heating.
6. Charge the electrical battery from remaining renewable surplus.
7. Export remaining surplus when grid-connected; otherwise curtail it.

The grid import limit applies to the combined base electrical load and electric thermal sources. Grid availability is supplied per interval; island operation never imports energy from the grid.

## Component models

### Heat pump

The heat pump uses a user-supplied outdoor-temperature/COP map and a rated thermal output limit. COP is linearly interpolated. Outside the supplied temperature range the nearest endpoint is clamped and the interval status is `CLAMPED`. The current screening model does not derate thermal capacity with outdoor temperature, model defrost, part-load cycling, flow temperature, domestic hot-water lift or auxiliary pumps. Those require manufacturer performance maps.

The model reports electric input and estimated environmental heat uptake (`useful heat - electric input`). COP below the supplied map's declared minimum is rejected.

### Electric boiler

Useful thermal output is limited by rated kW_th and input electricity is `heat / efficiency`. The difference is reported as conversion loss. This is a resistance-heating abstraction; it is not a heat pump.

### LPG boiler

Useful heat is limited by rated kW_th. Fuel consumption is reported in kWh_LHV as `useful heat / efficiency`; the difference is reported as boiler conversion loss. Conversion to litres or kilograms requires a declared LPG composition, calorific value and billing basis and is deliberately not guessed.

### Thermal stores

The integrated dispatch uses a lumped energy state for sand and water with fractional daily standing losses. It is not the detailed water tank temperature model and does not model stratification, flow, heat-exchanger approach temperatures, Legionella hygiene, pressure equipment or tank construction. The separate `simulate_water_tank` is a single-node temperature model.

## Input semantics

All energy profiles are interval energies, not average powers. Their lengths must match. `timestep_hours` is finite and positive. `wind_kwh` is a chronological interval-energy series. `outdoor_temperature_c` is a matching interval series; if omitted while a heat pump is enabled, 7 C is used as an explicit screening default. A production weather adapter must supply timestamps, timezone and provenance; those are not yet part of this function signature.

The battery starts at the configured initial SOC. The thermal stores start empty. No grid charging of the battery or thermal stores is performed.

## Validation and tests

The test suite covers grid-supplied heat pump and electric boiler operation, LPG fallback during an electrical island, combined PV/wind/battery/thermal-store operation, import-power limiting, component performance interpolation and per-bus/per-store balance residuals.

Passing these tests verifies the implementation's accounting and dispatch rules. It does not establish real-world COP, boiler efficiency, wind yield, PV yield, building heat demand or equipment suitability. Reference comparisons and measured-data validation remain required.
