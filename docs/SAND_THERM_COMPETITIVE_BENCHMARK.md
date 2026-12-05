# SANDTHERM and commercial sand-TES benchmark

**Prepared:** 2026-12-05  
**Purpose:** translate publicly available product information and general competitive practices into vendor-neutral ESO requirements.  
**Status:** research benchmark only. This document is not a supplier approval, engineering design, safety assessment, or independent verification of manufacturer claims.

## 1. Sources inspected

1. SANDTHERM technology page: https://www.sandtherm.eu/technologie-piskove-baterie
2. SANDTHERM M4 case-study/specification page: https://www.sandtherm.eu/prumyslova-akumulace-tepla-pripadove-studie
3. SANDTHERM technical datasheet PDF, version 2.3, valid from 2026-02-24: https://www.sandtherm.eu/documents/technicky-list-sandtherm-m4.pdf
4. SANDTHERM main product page: https://www.sandtherm.eu/
5. Peer-reviewed review: *Sand Batteries for Thermal Energy Storage: A Review of Operating Principles, Technologies, Challenges and Future Perspectives*, Energies/MDPI, 2026: https://www.mdpi.com/2571-8797/8/5/165
6. Independent context for a large commercial packed-bed installation: Polar Night Energy / Pornainen, Finland, as summarized in the cited review. The installation uses crushed soapstone, so it is a granular TES benchmark, not a quartz-sand material dataset.

Manufacturer webpages and datasheet are primary sources for what SANDTHERM publishes about its own product. They are not independent performance validation.

## 2. Extracted SANDTHERM claims — keep product versions separate

### Website / M4 presentation

The technology page describes:
- resistance-heater charging from PV surplus;
- a heavily insulated granular thermal core;
- PLC-based control and predictive operation using PV production, heat demand and energy prices;
- integration with heating / hot-water systems through heat-exchange equipment;
- monitoring and remote support;
- claims of up to 420 °C, 4 MWh in an ISO container, efficiency above 95%, and 30+ years of life.

The M4 case-study page additionally lists:
- 4 MWh useful thermal capacity;
- medium operating range 50–400 °C, maximum 420 °C;
- total mass approximately 68 t;
- dimensions 3,750 × 3,860 × 7,290 mm;
- silica sand;
- 600 mm FoamGlas insulation;
- standard installed power 10 kW, with possible increase;
- Siemens / Teco PLC and SANDTHERM app.

### Datasheet PDF, version 2.3, valid from 2026-02-24

The fetched PDF is titled as a SANDTHERM TES technical datasheet but its specification table identifies **model M5**, not M4. It lists:
- 5.5 MWh useful thermal capacity;
- total mass approximately 68 t and the same external dimensions;
- an internal insulation entry of FoamGlas, 600 mm, nominal lambda about 0.04 W/(m K);
- an accumulator medium described as a proprietary mineral mixture, not silica sand;
- medium operating range 50–350 °C, maximum 380 °C;
- 10 kW standard installed charging power, with possibility to increase;
- 12 heating units and four independent sections;
- discharge via a high-temperature heat-transfer medium and external heat exchanger;
- nominal discharge power 11 kW in the table and a separate statement of stable output up to 12 kW;
- Siemens / Teco PLC, temperature and pressure instrumentation, local/remote app;
- Modbus TCP/IP and OPC UA integration;
- a performance table with output values varying with heat-transfer-medium temperature, including a reported value as high as 17.6 kW at 194 °C.

The same PDF also states resistance conversion above 98%, a long lifetime claim, and indicative investment figures. These are manufacturer statements, not independent measurements. The published price and payback claims are not adopted as generic ESO market prices.

## 3. Source inconsistencies and data-quality flags

The sources do not describe one unambiguous, internally consistent product configuration:

| Parameter | Website M4 | PDF v2.3 M5 | ESO treatment |
|---|---|---|---|
| Model | M4 | M5 | Separate records; never merge |
| Useful capacity | 4 MWh | 5.5 MWh | Vendor claim, configuration-specific |
| Medium | Silica sand | Proprietary mineral mixture | Separate material identities |
| Operating range | 50–400 °C | 50–350 °C | Separate limits |
| Maximum temperature | 420 °C | 380 °C | Do not select one as universal |
| Total mass | ~68 t | ~68 t | Not automatically equal to media mass |
| Charging power | 10 kW standard, can increase | 10 kW standard, can increase | Ambiguous system/section rating; require user or supplier confirmation |
| Discharge power | 12 kW described as stable | 11 kW table; up to 12 kW in text; table varies by temperature | Use a temperature-dependent curve only after clarifying its test boundary |
| Efficiency | >95% / 98% statements | >98% electric-to-heat statement | Different efficiency boundaries; do not collapse into one number |

**Important:** the 98% resistance conversion statement is not the same as storage retention efficiency or delivered-heat efficiency. ESO must distinguish:
1. electrical-heater conversion efficiency;
2. thermal charging efficiency into the storage medium;
3. standby retention over a declared duration and ambient condition;
4. discharge / heat-exchanger delivery efficiency;
5. auxiliary electricity (fans, pumps, controls);
6. total useful heat delivered divided by total electrical input over a declared cycle.

The M4 and M5 data must remain separate, versioned and marked `manufacturer_claim`. Do not infer that M5 uses quartz sand or that M4 uses the M5 mineral mixture.

## 4. Sanity checks — calculations are not validation

For an illustrative 68,000 kg medium mass, constant cp = 0.84 kJ/(kg K), and 50 → 350 °C:
`Q = m cp ΔT / 3600 = 4,760 kWh_th`.

This is an ideal sensible-heat calculation, not a prediction of useful capacity. The 68 t value is stated as **total system mass**, not explicitly the mass of storage medium. Actual cp varies with temperature and material composition, and not all sensible heat may be practically usable at the required outlet temperature. Therefore this calculation must not be used to confirm or refute the 5.5 MWh M5 claim.

A 10 kW heater would require at least 550 hours to deliver 5.5 MWh at 100% conversion and with no losses. A 100 kW heater would require at least 55 hours. The datasheet says the installed charging power can be increased, but does not unambiguously state the exact standard system boundary for the 10 kW figure. ESO must therefore model charge power independently of thermal capacity.

The external dimensions with a nominal 600 mm insulation layer suggest that internal volume and usable media volume are substantially smaller than the outer container volume. Do not derive the media mass from total mass or assume the 600 mm insulation thickness applies identically to every surface without a construction drawing.

## 5. Features worth adopting in ESO — vendor-neutral

### A. Modular thermal-storage plant

- One plant can contain one or more independently configurable storage modules.
- Each module has its own mass, geometry, material, insulation, maximum temperature, heater and sensors.
- Shared equipment (PLC/HEMS, pumps/fans, heat exchanger, manifolds) is modelled once and allocated across modules.
- Capacity scaling is not assumed to be perfectly linear: surface-area losses, shared equipment, pressure losses, module sequencing and thermal coupling matter.
- Compare one large module against multiple parallel modules, including redundancy and partial-load operation.

### B. Multiple charging sources

Support separate, metered charging routes:
- PV surplus;
- grid electricity under fixed, dual-rate NT/VT, time-of-use or dynamic/spot pricing;
- recoverable industrial / building waste heat where a measured temperature and flow profile exists;
- other thermal sources only when explicitly selected and modelled.

Each route must carry its own conversion losses, maximum power, availability, cost and emissions assumptions. A thermal store is not an electrical battery and must not be credited with returning electricity unless an explicit heat-to-power conversion device is modelled.

### C. Realistic heat delivery chain

Represent the complete path:
storage nodes → heat-transfer medium / air circuit → internal or external heat exchanger → hydraulic separation → building heating / DHW / process heat.

Model temperature-dependent discharge power, minimum useful outlet temperature, return temperature, heat-exchanger approach temperature, flow limits, pump/fan electricity and auxiliary losses. A single fixed kW rating is only an optional screening approximation.

### D. Predictive supervisory control

Adopt the product idea, not a vendor's proprietary algorithm:
- forecast PV generation, heat demand, weather and tariffs;
- decide charge/discharge windows and reserve state;
- optimise useful heat cost, peak import, self-consumption and unmet heat;
- allow minimum reserve and user override;
- report why a decision was made and compare forecast against actual operation.

Start with deterministic rule-based and rolling-horizon optimisation. Machine learning is optional and must not be claimed as validated until trained and tested on suitable measured operational data.

### E. Monitoring and interoperability

Define a vendor-neutral read-only telemetry contract for:
- temperatures at multiple axial/radial positions;
- inlet/outlet and return temperatures;
- mass/volume flow;
- differential pressure;
- heater electrical power and energy;
- fan/pump power;
- valve/contactor states, alarms and sensor quality.

Plan adapters for Modbus TCP and OPC UA, with Home Assistant / Loxone / Siemens LOGO! / PLC integrations as separate gateways. ESO remains supervisory. Certified local controllers, interlocks, over-temperature protection, flow proving, pressure protection and electrical protection remain independent. No automatic PLC code deployment in the design optimizer.

### F. Monitoring, maintenance and reliability

Add operating-hour and cycle counters, thermal gradients, pressure-drop trend, fan/pump energy, sensor plausibility, insulation-loss trend and maintenance flags. Predictive maintenance is a future analytics feature, not a promise of fault prediction without validated failure data.

### G. Transparent economics

Report:
- CAPEX separated into media, vessel, insulation, heaters, heat exchanger, ducts/pipes, fans/pumps, controls, civil works and installation;
- charging electricity by source and tariff;
- auxiliary electricity;
- useful delivered heat, unmet heat and backup boiler use;
- annual cycle count and equivalent full cycles;
- degradation / replacement assumptions, maintenance and financing;
- LCOS / levelized useful heat cost, NPV and payback with uncertainty bands.

Never use vendor marketing prices as a default generic price.

## 6. Model architecture and validation gates

Keep two distinct model levels:

1. **Screening / lumped store:** fast hourly energy-state model for whole-system dispatch and early sizing.
2. **Detailed packed-bed model:** transient axial solid nodes, fluid flow, pressure drop, heat transfer, wall loss and later temperature-dependent material properties. It remains a specialist model until validated.

The detailed model should eventually export a reduced-order performance map for dispatch: charge power vs state/temperature, discharge power vs temperature and flow, standing loss vs state and ambient, auxiliary electricity, and operating constraints. The map must carry model version and validity domain.

Before adopting any vendor benchmark as a validated target, require:
- exact model/version and configuration;
- media mass and composition, particle size distribution and packing fraction;
- heater rating and electrical measurement boundary;
- temperature sensor locations and calibration;
- inlet/outlet/return temperature and flow data;
- ambient temperature and test duration;
- time series for charging, standby and discharge;
- uncertainty and test protocol.

A matching experimental dataset should be used for validation. A datasheet, CE declaration, energy balance closure or successful CI test alone does not establish predictive accuracy.

## 7. Competitor practices to adopt selectively

- From SANDTHERM: modular system architecture, explicit integration/heat-exchanger layer, PLC telemetry, PV/price/heat-demand predictive scheduling and service-oriented monitoring.
- From Polar Night Energy / industrial packed-bed practice: separate the storage medium from the heat-transfer circuit and model high-temperature packed-bed operation and thermocline behaviour.
- From NREL SAM / REopt and HOMER-style tools: scenario comparison, chronological dispatch, sensitivity analysis, explicit system boundaries and economics.
- From PyPSA / oemof: use established optimisation backends behind a stable ESO adapter instead of writing every solver from scratch.
- From EnergyPlus / Modelica: use reference models for building heat demand, stratified water tanks and component-level thermal dynamics.

Do not copy proprietary designs, patented construction details, control algorithms, marketing assumptions or unverified performance figures. Reuse general engineering concepts and open, license-compatible methods.

## 8. Implementation backlog

1. Create versioned SANDTHERM M4 and M5 benchmark records with provenance and conflict flags.
2. Add generic multi-module thermal plant schema; do not hard-code a SANDTHERM-only product into the core.
3. Add separate charge-source interface (PV surplus, grid tariff, recoverable waste heat).
4. Add heat-delivery interface with heat exchanger, secondary loop and minimum delivery temperature.
5. Add modular auxiliary power and pressure-loss accounting.
6. Add supervisory dispatch inputs for PV forecast, heat demand and tariff forecast.
7. Add read-only telemetry data contract; implement protocol adapters only after the simulation API is stable.
8. Add scenario comparison for capacity, charge power, discharge power, insulation and module count.
9. Add uncertainty/sensitivity reports and full useful-heat cost.
10. Validate against manufacturer time series or an instrumented pilot before claiming accuracy.

## 9. Decision

Adopt the **functional architecture** (modularity, multi-source charging, heat-exchanger delivery, predictive supervisory control, telemetry and economics). Do not adopt SANDTHERM's specific dimensions, prices, capacity, efficiency, lifetime or material values as generic defaults. Keep M4 and M5 as separate manufacturer-claim benchmark configurations with explicit contradictions and unresolved fields.
