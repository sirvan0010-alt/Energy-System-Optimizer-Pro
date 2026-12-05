# Thermal technology and component catalog

**Status:** domain scope and interfaces defined. Initial screening implementations now exist for a COP-map heat pump, electric resistance boiler, LPG boiler and lumped/single-node thermal storage. Detailed performance maps, hydraulic networks and independent physical validation remain pending. Residential buildings, cottages and small premises are the initial target.

## 1. Scope decisions

Included: heat pumps (air-to-air, air-to-water, ground-to-water, water-to-water); electric boilers and resistance heaters; natural-gas and LPG boilers; wood, pellet and wood-chip boilers; air and hydronic fireplace inserts/stoves; district heating; recoverable waste heat; ventilation heat recovery and optional post-heaters.

Explicitly excluded: hydrogen in every form; oil-fired boilers including heating oil; solar-thermal collectors; gas-fired cogeneration; biogas cogeneration; domestic biogas production.

Photovoltaics remain in the electrical-generation catalog. PV surplus may feed a compatible electric heater, heat pump or thermal store, but that is not solar-thermal generation.

## 2. Component roles

1. **Sources/fuels:** grid/PV/battery electricity, natural gas, LPG, wood, pellets, wood chips, district heat, ambient air, ground, water and recoverable waste heat.
2. **Converters:** heat pumps, boilers, direct electric heaters, fireplaces/stoves, ventilation heat-recovery units and heat exchangers.
3. **Thermal storage:** DHW cylinder, buffer/accumulator tank, stratified tank, building thermal mass, sand/high-temperature store and PCM store.
4. **Distribution:** hydronic circuits, manifolds, pumps, mixing valves, air ducts, fans and heat exchangers.
5. **Loads/services:** space heating, DHW draw, pool heating, ventilation-air heating, process heat and drying.

A DHW cylinder and buffer tank are stateful storage nodes, not simple terminal loads. They have charge/discharge ports, standing losses and (for DHW) a hot-water draw profile.

## 3. Source and converter archetypes

| Archetype | Inputs | Outputs | Required model data |
|---|---|---|---|
| Air-to-air heat pump | electricity, ambient air | heated/cooled air | capacity and COP/EER maps, defrost, modulation limits |
| Air-to-water heat pump | electricity, ambient air | hot/chilled water | capacity/COP maps vs outdoor and leaving-water temperature, defrost, flow limits |
| Ground-to-water heat pump | electricity, ground loop/brine | hot/chilled water | capacity/COP maps, brine temperatures, source-loop flow and pump power |
| Water-to-water heat pump | electricity, source water | hot/chilled water | source/sink temperatures, flow, capacity/COP maps and source availability |
| Electric boiler | electricity | hot water | input/output power, efficiency, modulation/stages, flow and temperature limits |
| Resistance heater | electricity | heat to water, air or compatible thermal mass | rated power, stages, efficiency and explicit thermal coupling |
| Natural-gas boiler | natural gas, auxiliaries, combustion air | hot water or hot air (variant) | fuel calorific-value basis, efficiency curve, modulation, flue/standby losses |
| LPG boiler | LPG, auxiliaries, combustion air | hot water or hot air (variant) | fuel type/calorific value, efficiency curve, modulation and supply constraints |
| Wood boiler | wood, combustion air, auxiliaries | hot water | moisture, fuel energy basis, batch/load curve, buffer requirements |
| Pellet boiler | pellets, electricity, combustion air | hot water | fuel quality, feed rate, modulation, ignition/standby use, minimum run time |
| Wood-chip boiler | wood chips, electricity, combustion air | hot water | moisture, particle quality, feed system, modulation and storage |
| Air fireplace insert / stove | logs, combustion air | warm air/radiant heat | batch burn curve, room-side output and combustion air |
| Hydronic fireplace insert | logs, combustion air | hot water + room-side heat | water/room output split, minimum flow, overheat protection and buffer |
| District heating interface | district hot-water supply/return | building hot water | supply/return temperature, available power, tariff and exchanger approach |
| Waste-heat recovery | recoverable heat stream | hot water, warm air or process heat | source temperature/profile, availability, fouling, exchanger UA and auxiliary power |
| Ventilation heat recovery | extract/outdoor air, fan electricity | preheated supply air | sensible/latent effectiveness, frost protection, fan power, leakage and bypass |
| Ventilation post-heater | electricity or hot water, supply air | heated supply air | rated power, airflow, inlet/outlet temperatures and control limits |

Heat pumps must use performance maps or a clearly labelled approximation. A single fixed COP is not acceptable for final sizing. Combustion models must distinguish fuel input from useful heat and state whether efficiency uses LHV or HHV.

## 4. Thermal loads and delivery terminals

| Load/terminal | Required interface | Main inputs |
|---|---|---|
| Hydronic underfloor heating | hot-water supply/return | design temperatures, flow, emitter curve, floor limits and room demand |
| Electric underfloor heating | electricity | installed W/m², zone area, floor thermal mass, control and duty limits |
| Hydronic radiators | hot-water supply/return | emitter output curve, design temperatures, flow and room demand |
| Electric radiators/panels | electricity | rated power, zone and thermostat schedule |
| Hydronic fan coil | hot/chilled water + fan electricity | water temperatures/flow, air flow, fan power, sensible/latent output |
| Warm-air distribution / air handler | hot air or hot-water coil + fan electricity | airflow, temperature rise, fan power and duct losses |
| Wall heating/cooling | hydronic or electric variant | active area, surface limits, temperatures and output curve |
| Radiant ceiling | hydronic or electric variant | active area, surface limits and output curve |
| Ventilation supply-air load | heated/cooled supply air | airflow, outdoor/target temperature and schedule |
| DHW draw | DHW service | draw profile, cold-water temperature, delivery temperature and hygiene constraints |
| Swimming pool | water heating circuit | pool volume, cover, ambient conditions, evaporation and target temperature |
| Process heat / drying | explicitly typed heat medium | process temperature, power/time profile, return conditions and interruption limits |
| Building thermal mass | heat transfer through envelope/emitters | effective capacity, losses, comfort bounds and occupancy |

A physical terminal may be represented as a load profile or a detailed component model. Do not double-count both.

## 5. Storage components

- **DHW cylinder:** hot-water draw, cold-water inlet, heater/coil ports, standing losses, optional stratification and hygiene schedule.
- **Buffer/thermal accumulator:** charge/discharge ports, state in kWh_th and/or node temperatures, standing losses, mixing and flow limits.
- **Stratified water tank:** multiple temperature nodes, vertical conduction, inlet/outlet ports, inversion mixing and optional heat exchangers.
- **Building thermal mass:** effective-capacitance model first; detailed building model only when inputs justify it.
- **Sand/high-temperature store:** screening model initially; stored heat is not directly recoverable as electricity.
- **PCM store:** latent/sensible enthalpy curve, phase-change range and hysteresis where material.

Water and sand stores store thermal energy, not electricity. Electricity generation from stored heat is out of scope unless a separately modelled conversion device is explicitly added.

## 6. Typed ports and connection graph

Each component exposes named ports. A port definition includes:
- stable port ID and direction (in, out, bidirectional);
- carrier (AC/DC electricity, natural gas, LPG, wood, pellets, wood chips, air, water, brine, heat, cooling or DHW);
- medium/state where relevant (air, liquid water, brine; supply/return pair);
- allowed temperature, pressure, flow and power ranges;
- unit conventions and whether values are interval energy, average power or instantaneous state.

Connections are valid only when carrier and physical boundary are compatible. Examples:
- An air-to-air heat pump supplies conditioned air; it cannot connect directly to hydronic floor heating or a DHW tank.
- An air-to-water heat pump can connect to a hydronic manifold or compatible tank coil.
- An electric heater requires an electrical input and defined thermal coupling.
- A hydronic fan coil needs water-side, air-side and fan-electricity interfaces.
- A tank is a stateful finite store, not an unlimited heat source.

The graph must support multiple sources feeding a common store/circuit, one source feeding several loads through suitable distribution equipment, and priority/availability control. Mixing valves, pumps, fans, heat exchangers and distribution losses must be explicit where material.

## 7. Simulation contract and diagnostics

Every thermal component will eventually implement a common step contract conceptually equivalent to:

    step(state, inputs, dt) -> state_next, outputs, diagnostics

Minimum outputs:
- electrical input in kW_e / kWh_e;
- fuel input with explicit fuel unit and energy basis;
- useful thermal output in kW_th / kWh_th, separated by carrier/temperature level;
- rejected/ambient heat and conversion/distribution losses;
- operating mode, on/off state, modulation and unmet demand;
- constraints, warnings and data-quality/confidence labels;
- per-step and cumulative energy-balance residuals.

All series use explicit timestamps, timezone policy, interval semantics and units. Do not combine electric and thermal energy in an untyped energy field. Reject incompatible ports and invalid physical ranges before simulation.

## 8. Control modes and safety

Technology selection states: AUTO, PREFER, REQUIRED, EXISTING, EXCLUDE. Runtime dispatch may prioritize comfort/DHW, lowest operating cost, PV self-consumption, emissions (when sourced factors exist), battery reserve, tank hygiene constraints, grid-import limits, equipment minimum run/off times and user schedules.

Safety functions are not optimizer outputs. Independent certified protections (combustion safeguards, pressure/temperature relief, heat-pump flow/frost protection, electrical protection and anti-islanding) remain in equipment/local controllers and require qualified design.

## 9. Implementation sequence

1. Freeze this domain catalog and port vocabulary.
2. Add machine-readable archetype definitions with schema validation.
3. Add graph connection compatibility validation (no physics simulation yet).
4. Define unit-safe state/input/output contracts and energy-balance diagnostics.
5. Implement and test individual component step models.
6. Implement hydraulic/air distribution and storage interactions.
7. Integrate with chronological building/electrical dispatch.
8. Add sizing/optimization and manufacturer-specific records only after generic archetypes are validated.

## 10. Limitations

This catalog is a domain specification, not proof that each archetype is implemented, commercially available in every region or suitable for a building. Product performance, prices and installation requirements must come from dated manufacturer/official data or user inputs. The software does not replace heat-loss calculations, hydraulic/flue design, pressure-vessel compliance, fire safety or commissioning.
