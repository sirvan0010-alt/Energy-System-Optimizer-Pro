# Sand battery heating and heat-transfer architectures

## Purpose

This document records the physical arrangements that the sand-battery simulator must distinguish. A sand store is not defined by the sand alone: the heater, heat-transfer fluid, embedded exchanger, blower, vessel and discharge interface determine usable power, losses and operating limits.

This is an engineering concept catalogue, not a construction drawing or equipment specification.

## 1. Reference commercial arrangement: closed-loop hot air

Polar Night Energy describes a closed-loop air heat-transfer system. Electrical resistance heaters heat the circulating air; a blower moves it through a network of pipes embedded in the granular storage medium. During discharge, the same general air circuit extracts heat and transfers it through an external heat exchanger to water, steam or process air.

This is an important correction to a common mental picture: the commercial reference is not simply a large electric immersion rod buried in sand, nor does it require one continuous spiral tube. It uses a resistance air heater and a distributed pipe network through the storage.

Reference sources:
- Polar Night Energy, “What Is a Sand Battery?”: https://polarnightenergy.com/news/what-is-a-sand-battery/
- Polar Night Energy product overview: https://polarnightenergy.com/sand-battery/
- COMSOL case description of the Tampere pilot: https://www.comsol.com/story/heating-buildings-with-solar-energy-stored-in-sand-105101
- Chemical Engineering report on the 8 MWh Vatajankoski installation: https://www.chemengonline.com/thermal-energy-storage/

## 2. Architectures to model

### A. Electric resistance air heater + embedded air pipes

- A separate industrial resistance heater warms air.
- A blower circulates the air through pipes or ducts embedded in the sand.
- Charging: hot air transfers energy to the sand.
- Discharging: the sand heats the air; the hot air feeds an external air-to-water/process heat exchanger.
- Can use a closed loop; fan, valves, bypass and heat exchanger are outside the hot storage vessel.
- Advantages: electrical heater remains accessible; no live electrical element needs to be buried in the granular bed; charging and discharging can use the same heat-transfer circuit.
- Design issues: pressure drop, blower parasitic power, pipe distribution, thermal expansion, leak tightness and temperature uniformity.

### B. Embedded indirect pipe / tube exchanger

- A tube coil, serpentine, manifold or multiple parallel tubes are embedded in the sand.
- A heat-transfer fluid flows inside the tubes; it can be air or a compatible liquid/gas selected for the temperature and pressure.
- Heat crosses the tube wall; the fluid does not mix with the sand.
- This is the closest match to the user's proposed spiral tube.
- A single long narrow coil can create high pressure drop and uneven temperature; parallel circuits and accessible headers may be preferable.
- The model must represent tube geometry, material, wall thickness, fluid, flow rate, pressure drop and heat-transfer area.

### C. Direct resistance elements in the hot zone

- Industrial resistance elements are placed in a purpose-designed heater chamber or protected channels among/around the granular medium.
- Candidate element families include metallic FeCrAl/NiCr resistance elements, silicon-carbide (SiC) rods/tubes and molybdenum-disilicide (MoSi2) elements.
- Direct burial in ordinary fine sand is NOT assumed safe or suitable. Contact pressure, abrasion, local hot spots, thermal expansion, electrical insulation, element replacement and electrical clearances need a purpose-built design.
- For a first domestic-scale concept, model elements in replaceable ceramic/metal protection sleeves or a separate air-heater chamber rather than silently assuming bare rods can be buried in sand.

### D. External heated-air plenum / channels

- The heater warms air in an external duct or plenum.
- Air enters engineered channels or a structured porous bed rather than relying on uncontrolled flow through very fine filter sand.
- May reduce the difficulty of replacing the heater, but channel distribution and bypassing need to be modeled.
- Distinguish this from air flowing uniformly through the entire packed bed.

### E. Combined / hybrid

- Resistance air heater for charging, embedded pipe network for storage and extraction.
- Alternatively, a protected direct heater can provide charging while a separate tube circuit extracts heat.
- Separate charge and discharge power ratings are allowed; they need not be equal.

## 3. Heating-element families and catalogue examples

The equipment catalogue must separate (1) manufacturer-published facts, (2) derived example calculations, and (3) generic archetypes. Element temperature is not the same as sand temperature or useful outlet-air temperature.

### Silicon-carbide (SiC) elements — industrial furnace class

Manufacturer reference: Kanthal Globar.
- Kanthal states element temperatures up to 1,625 °C for its SiC range.
- Standard product families include round rods/tubes and multi-leg forms; published diameter ranges depend on family.
- Globar SG/SR standard diameters: 12–54 mm; custom sizes up to 75 mm may be available.
- Kanthal explains that SiC elements do not have one fixed watt rating: allowable power depends on required temperature, atmosphere, operating cycle and element surface loading.
- Kanthal gives a usual surface-loading range of approximately 3–8 W/cm² for SG/SR, subject to furnace design and life requirements.

Illustrative derived sizing example (NOT a quoted Kanthal product rating):
- cylindrical hot zone diameter 25 mm, hot-zone length 1,000 mm;
- surface area = π × 2.5 cm × 100 cm ≈ 785 cm²;
- at 3–8 W/cm², derived electrical loading ≈ 2.36–6.28 kW per element.
Actual permissible loading must be selected from the manufacturer's curves for the real element, atmosphere, furnace temperature and cycle.

Sources:
- https://www.kanthal.com/products/furnace-products-and-heating-systems/electric-heating-elements/silicon-carbide-heating-elements/
- https://www.kanthal.com/en/products/furnace-products/electric-heating-elements/silicon-carbide-heating-elements/element-grades/globar-sg-and-sr/
- https://www.kanthal.com/globalassets/kanthal-global/downloads/silicon-carbide-heating-elements-globar-sg-and-sr_b_eng_lr.pdf

### Molybdenum disilicide (MoSi2) elements — very-high-temperature furnace class

- A candidate family for furnace temperatures above the usual sand-battery operating range.
- Not the default choice for a domestic 200–600 °C sand store: it is typically an unnecessarily high-temperature element family and needs careful start-up/oxidation management.
- Keep as an optional equipment archetype for research and industrial scenarios, not a recommended default.

### Metallic tubular resistance elements / high-temperature air heaters

Watlow high-temperature tubular family (published reseller page reproducing Watlow specifications):
- sheath diameter 9.52 or 10.9 mm;
- maximum sheath length stated as 275 in (about 6.99 m);
- alloy 600 sheath;
- stated process-air applications above 704 °C and maximum sheath temperature about 983 °C;
- custom formed shapes and power/voltage are specified per application; no single universal kW rating is implied.

OhmEx LEH-A industrial electric air heater datasheet:
- available heater powers up to 5,000 kW;
- operating temperatures up to 600 °C;
- standard supply 230/400 V, special voltages up to 690 V;
- stainless / Incoloy-family sheathed elements are described.
This is a large industrial product range, not a suitable assumed size for a home installation.

Sources:
- https://www.zesta.com/Products/Heaters/Tubular-Heaters/High-Temperature-Tubular-Heaters
- https://ohmex.de/assets/Datenblaetter-Engineering-Produkte/Lufterhitzer-LEH-A.pdf

## 4. How power and dimensions should be represented

A catalogue record must not store only “heater = 6 kW”. It should include:
- manufacturer, exact family/model, datasheet URL, retrieval date and evidence type;
- element material and sheath material;
- element geometry: rod, tube, U, W, helical, cartridge, duct/flange heater;
- diameter, hot-zone length, cold-end length and overall length;
- rated voltage, phase, resistance and rated power where published;
- surface loading (W/cm²) and the temperature/atmosphere conditions it applies to;
- maximum element/sheath temperature, maximum process-fluid temperature and recommended operating range as separate fields;
- permitted atmosphere, pressure, flow and installation orientation;
- control method, thermocouple location, over-temperature protection and replaceability;
- whether data are manufacturer-published, derived, assumed or unknown.

The simulator should calculate the installed element count and aggregate power only after selecting a specific family and a permissible surface loading. It must not infer a manufacturer's rating from geometry alone.

## 5. Required simulator inputs and outputs

### Heater inputs
- architecture: air heater / embedded indirect exchanger / protected direct element / channel heater / hybrid;
- element family and optional catalogue model;
- number of elements;
- rated voltage, phase and electrical power;
- element diameter and heated length;
- surface loading;
- heater efficiency (default near 1 for resistance conversion, but electrical auxiliaries are separate);
- inlet-air temperature, mass flow and target outlet-air temperature;
- maximum element/sheath temperature and control limit.

### Thermal / hydraulic outputs
- electrical charging power and energy;
- air outlet temperature and heat rate;
- heat delivered to the solid bed;
- temperature difference and thermal approach;
- pressure drop through heater, pipes and bed;
- blower electrical power;
- element surface loading and estimated element temperature (only if a validated correlation/map exists);
- maximum sand-node temperature and temperature uniformity;
- thermal losses, energy-balance residual and limiting component.

## 6. Safety and modeling boundaries

- Never treat a manufacturer's maximum element temperature as a permissible sand temperature.
- Never assume that a bare energized element may be buried directly in sand.
- Heater and vessel require independent over-temperature protection, suitable electrical isolation, grounding, contactor isolation and fail-safe airflow interlocks.
- Loss of airflow must trip or reduce heater power before the element or duct overheats.
- Include thermal expansion, pressure relief where applicable, insulation temperature limits, fire separation and service access in the later engineering design.
- The current packed-bed model is a screening model; it does not calculate heater element temperature, tube stress, electrical clearances or certified safety limits.

## 7. Recommended development sequence

1. Add architecture selection and separate heater / exchanger / blower component records.
2. Add generic heater archetypes and source-backed catalogue examples above.
3. Add a first-principles air-heater energy model (air mass flow × heat capacity × temperature rise) and electrical power accounting.
4. Couple heater outlet air to the existing packed-bed model without yet replacing whole-system dispatch.
5. Add pressure-loss contributions from heater core, manifolds, pipes and heat exchanger.
6. Validate against manufacturer curves or a small instrumented test rig before equipment sizing.


## 8. Implemented screening models

The following code is now present in `eso/sand_heating.py`:

- `HEATING_ELEMENT_CATALOG` with source-linked Kanthal Globar SG/SR SiC and Watlow high-temperature tubular reference families.
- `size_cylindrical_element`: computes active cylindrical area and a power interval from an explicitly selected surface loading. This is a geometry/loading estimate, not a supplier rating.
- `ElectricAirHeaterSpec` and `heat_air_electrically`: electrical input, conversion efficiency, air mass flow, heat capacity, maximum outlet temperature, unmet heat and heater pressure loss.
- `simulate_electric_air_heated_sand_bed`: passes the calculated heater outlet-air profile into the existing transient packed-bed model and accounts for heater electricity and combined heater/bed blower pressure loss.
- `EmbeddedTubeSpec` and `simulate_embedded_tube_sand_bed`: indirect tube-to-sand transfer with axial sand nodes, quasi-steady fluid segments, reverse-flow operation, wall losses, Darcy-Weisbach screening pressure loss and auxiliary blower/pump power.

The tube model treats the user-supplied overall heat-transfer coefficient as an input. It does not derive U from tube-wall conductivity, contact resistance, packed-bed conduction or radiation. The fluid-side friction factor uses a laminar expression below Re 2300 and a Blasius turbulent approximation above it; transitional flow and complex manifolds require better correlations. The model currently assumes one equivalent tube circuit and uniform division of tube length across axial nodes.

## 9. Important interpretation limits

- The SiC element sizing function uses only the cylindrical active surface. It does not include cold ends, terminals, support geometry, voltage/resistance curves, ageing or temperature-dependent resistance.
- A catalogue maximum element temperature is not a permissible sand, tube, vessel or process-fluid temperature.
- Heater efficiency is a user input; resistance conversion is near unity but heat loss from the external heater, wiring and auxiliaries is not automatically included.
- The coupled hot-air function reports the combined pressure-drop total and corresponding blower electricity. It assumes one blower efficiency for the combined circuit.
- The embedded tube model is a simplified transient exchanger approximation, not a full conjugate heat-transfer or tube-stress model.
- Directly burying live bare elements in ordinary filter sand is not a supported safe configuration.
- Experimental validation against a real instrumented storage bed remains a release gate.


The electric-air circuit pressure budget is split into heater core, ducts, manifolds, embedded pipes, external heat exchanger, and valves/fittings. The embedded-tube circuit separately accepts manifold, external heat-exchanger, and valves/fittings losses in addition to the tube-friction and minor-loss calculation. These are explicit inputs until component-specific manufacturer curves or geometry are available.


## 10. Added protected direct-resistance and comparison models

The code now also includes:

- `ProtectedDirectHeaterSpec` and `simulate_protected_direct_heater_sand_bed`: resistance elements are assumed to sit in replaceable protected channels. Their heat delivery is limited by rated electrical power and a simple `U × A × (maximum sheath temperature − mean sand temperature)` transfer limit. Bare live rods buried in loose sand are not represented.
- Element-bank sizing: choose the number of elements and obtain per-element and aggregate active area and estimated power.
- Optional heater supply metadata: voltage and one-/three-phase supply. The electric air-heater model reports ideal resistive rated current when both voltage and phase count are supplied; actual wiring, connection topology, protection and power-distribution design remain outside the model.
- `compare_sand_heating_architectures`: runs protected direct resistance, electric hot-air and embedded-tube arrangements from the same initial bed state. Air and tube circuits accept separate fluid schedules; compare stored heat, electrical and auxiliary energy, temperature distribution and pressure losses only with consistent scenario boundaries.

The protected direct-heater model uses uniform heat distribution over the sand nodes and a user-supplied overall U value. It is a screening model, not a local element-temperature or sheath-stress solver. The comparison helper does not claim that different fluid schedules or heat sources are equivalent; it simply executes the three independent cases side by side.
