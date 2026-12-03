# Off-grid and 100% renewable independence mode

## Purpose

Provide an explicit design mode for users who want to operate a property without routine external energy imports. This is a first-class project objective, not a preset equipment package. The user chooses which technologies may be considered; the optimizer sizes and combines only feasible options and explains infeasible targets.

## User-facing modes

- Grid-connected self-consumption.
- Grid-connected with backup capability.
- Hybrid / weak-grid.
- Islandable system with intentional grid disconnection.
- Fully off-grid design.
- 100% renewable operational-energy target.

The UI must explain that these labels describe different things. A grid-connected system can have high annual self-sufficiency without being able to operate during an outage. A system can balance annual renewable generation and consumption yet still fail during a winter low-resource spell.

## User-configurable technology selection

Every technology family uses the same per-project selection state:

- **Auto:** eligible for consideration when local resources, constraints and data support it.
- **Include / prefer:** include in the candidate search, subject to physical feasibility. The user may choose whether this means mandatory or preferred.
- **Exclude:** do not use in candidate solutions.
- **Existing:** model an already-installed asset with its remaining life and operating constraints.

Technology families include:

### Renewable generation
- Solar PV (roof, façade, ground-mounted, tracking where suitable).
- Solar thermal.
- Wind turbines (horizontal and vertical axis; power curve and hub-height wind data required).
- Micro-hydro / run-of-river where legally and physically available.
- Sustainable biomass / biogas CHP or boilers, only when feedstock availability and replenishment are explicitly modeled.
- Other user-defined renewable generators through a documented plugin/model interface.

### Electrical storage and conversion
- LFP and other lithium-ion chemistries (including user-selected LiPo where a stationary product is actually specified).
- Sodium-ion and other validated stationary battery chemistries.
- Lead-acid and flow batteries where relevant.
- Inverters, rectifiers, DC/DC converters and backup generators.
- Hydrogen chain: electrolyzer, storage, fuel cell or generator, compression and conversion losses.
- EV smart charging and V2H/V2G only when the exact vehicle, charger, firmware, grid rules and warranty support bidirectional operation.

### Thermal storage and heating
- Hot-water tanks and stratified buffers.
- Building thermal mass and underfloor heating.
- Sand / high-temperature sensible-heat storage.
- Phase-change materials.
- Borehole, pit, aquifer or other seasonal thermal storage where site conditions and permits allow.
- Air-, ground- and water-source heat pumps with temperature-dependent capacity and COP maps.
- Biomass, solar thermal, electric and hybrid backup heating.

The catalog must distinguish electrical energy (kWh_e), thermal energy (kWh_th), electrical power (kW_e) and thermal power (kW_th). Thermal storage is not counted as an electrical battery. Any conversion of stored heat back to electricity requires an explicit conversion device and realistic efficiency, parasitic loads and temperature limits.

## Define what “100%” means

Never display a single unqualified “100% independent” badge. Report separate metrics:

1. **Annual renewable energy share:** renewable energy generated or sustainably supplied divided by operational energy demand, with export/import accounting stated.
2. **Annual self-sufficiency:** fraction of demand met without grid imports.
3. **Hourly / chronological autonomy:** fraction of time steps in which all modeled loads are served without external imports.
4. **Critical-load autonomy:** same metric for user-selected essential loads.
5. **Outage endurance:** duration for specified outage start dates and weather sequences before unmet load occurs.
6. **Renewable-fuel independence:** whether biomass or other fuels are produced on-site or require deliveries. Delivered biomass is not on-site energy independence.
7. **Operational vs lifecycle boundary:** operational energy independence does not mean the embodied energy of equipment, imported replacement parts or construction materials is independent.

A strict operational off-grid target means zero grid import over the complete modeled chronology, including all modeled end uses. If a fuel is imported, disclose it as an external energy input. The system must not quietly count annual exports in summer as if they were physically stored and available in winter.

## Location and resource assessment are mandatory

The user enters an address, selects a map point or enters coordinates. The system geocodes the chosen location and asks the user to confirm the map pin before using it. Do not silently use device location. Store the location only in the project file with explicit user consent; support approximate-location mode and local-only operation.

From the confirmed coordinates derive or retrieve:
- Time zone, elevation and local climate zone where available.
- Multi-year hourly or sub-hourly solar irradiance, ambient temperature and wind data.
- PV-relevant plane-of-array inputs after user roof orientation, tilt, horizon and shading are supplied.
- Wind speed distribution at relevant heights, terrain/roughness and turbine power-curve compatibility.
- Heating and cooling design conditions and degree-day context.
- Water resource only from user-supplied or authoritative measured flow, head, seasonal variation and legal/environmental constraints. A nearby river on a map is not proof of usable hydro potential.
- Space, roof, setbacks, noise, protected-area and planning constraints, with clear indication where legal verification is still required.

Data source adapters should be replaceable. Candidate sources include PVGIS / JRC for solar and PV climate inputs, ERA5 or national meteorological services for weather histories, Global Wind Atlas as a screening layer (not a substitute for on-site wind measurement), and authoritative national/local hydro and planning datasets where accessible. Record source, resolution, coverage period, retrieval date, units and uncertainty for every dataset.

## Weather chronology and stress testing

Use chronological simulations, not annual averages. Prefer multiple historical weather years (ideally 10+ years where reliable data is available) and preserve correlated solar, wind and temperature conditions. Do not combine independent worst-case solar and wind assumptions without explaining the scenario.

At minimum test:
- Typical year.
- Cold winter and high heating demand.
- Multi-day low-solar / low-wind periods.
- Long winter resource droughts from historical sequences.
- Heat waves and cooling peaks.
- Equipment outage and maintenance cases.
- Battery degradation and reduced usable capacity at low temperature / end of life.
- Forecast error and reserve margins.

User-selectable resilience scenarios: 3, 7, 14, 30 days and custom duration. These are stress tests, not universal guarantees.

## Optimization objectives and constraints

Support multi-objective optimization and Pareto comparisons for:
- Lowest lifecycle cost (CAPEX, replacement, OPEX, fuel, maintenance and residual value).
- Highest autonomy / lowest unserved energy.
- Highest critical-load resilience.
- Lowest emissions.
- Lowest land / roof / plant-room footprint.
- Lowest dependence on imported fuels and replacement consumables.

Hard constraints can include budget, roof/land area, maximum installed power, noise, height, grid limit, allowable technologies, equipment availability, minimum reserve, critical-load priority and user-defined maintenance capability.

Do not promise mathematical proof of a global optimum unless the solver and formulation justify it. Show solver status, feasibility, constraints, search limits and uncertainty.

## Required outputs

- Recommended equipment families, capacities and quantity ranges.
- Electrical and thermal one-line/block diagrams.
- Hourly energy balance, storage state of charge and thermal state.
- Seasonal surplus, curtailment and unmet-load charts.
- Required inverter, charger, generator and heat-pump peak powers.
- Battery usable capacity, power limits, degradation and replacement schedule.
- Thermal-store volume / mass, temperature range, losses and discharge limits.
- Hydrogen conversion chain and round-trip efficiency, if selected.
- Backup strategy, load-shedding tiers and outage endurance.
- Total lifecycle cost and sensitivity to weather, prices and equipment life.
- Explicit reasons for rejected or infeasible technologies.
- Assumptions, source provenance, confidence and missing measurements.

## Validation and safety

- Never infer wind-turbine suitability from regional average wind alone; request site measurement or clearly label screening uncertainty.
- Never size micro-hydro from a map or stream name alone; require measured seasonal flow, usable head, ecological flow and permissions.
- Never assume V2H/V2G capability from the fact that a vehicle is an EV.
- Never treat thermal storage as electricity storage.
- Never use annual net energy balance as evidence of islanded operation.
- Electrical protection, earthing, anti-islanding, battery/fire safety, pressure systems, structural loads and control interlocks require qualified design and local code compliance.
- The optimizer is a preliminary design and decision-support tool, not a certified engineering design or guarantee of uninterrupted supply.

## Acceptance criteria

A release claiming support for this mode must:
- Require a confirmed project location or an explicitly marked user-supplied weather dataset.
- Show which weather years and source data were used.
- Simulate at least hourly chronology across the selected period.
- Separate electricity and heat balances.
- Report grid imports, fuel imports and unserved load separately.
- Demonstrate a winter stress case and a user-selected outage case.
- Explain why any 100% target is infeasible under the selected constraints.
- Include automated tests for energy conservation, storage state bounds, unit consistency and no double-counting of exports.
