# Packed-bed sand battery model

## Scope and model architecture

`eso.sand_battery` is a transient, one-dimensional reduced model for a
cylindrical packed bed. Solid storage is represented by axial temperature
nodes. During each time step, air is treated as quasi-steady plug flow through
the nodes; solid-node energy changes dynamically. This is a Schumann-style
approximation, not a full transient gas-phase finite-volume solver.

It is separate from the legacy lumped `SandStoreSpec` in `eso.storage`.

## Material presets

- Pool-filter quartz sand, nominal particle diameter 0.6 mm (0.4–0.8 mm grading).
- Coarse silica sand, nominal diameter 1.4 mm (0.8–2.0 mm).
- Silica grit, nominal diameter 3.5 mm (2–5 mm).

Nominal particle diameter is representative, not a full particle-size
distribution. Density (2650 kg/m³) and specific heat (0.84 kJ/kg/K) are
screening defaults. Real design requires supplier data or measurements over
the actual temperature range.

## Calculations

- Packed-bed bulk density, volume, cross-section and equivalent cylinder
  diameter from mass, particle density, void fraction and bed height.
- Ideal sensible heat capacity.
- Air-to-solid heat transfer per axial node.
- Automatic particle convection estimate using a Wakao-style correlation:
  `Nu = 2 + 1.1 Re^0.6 Pr^(1/3)`; a fixed h value can be supplied instead.
- Charging and discharging with selectable flow direction (+1 / -1).
- Node temperatures, outlet-air temperature and signed heat transfer.
- First-order external wall heat losses integrated exponentially to avoid
  explicit-Euler overshoot in long no-flow steps.
- Ergun packed-bed pressure-drop estimate and ideal fan electrical power.
- Per-step energy-balance residual and over-temperature status.

Positive `air_heat_to_solid_kwh_th` charges the sand; negative values mean the
sand heats the air. Fan power is an electrical parasitic load and is not
subtracted from thermal capacity.

## Validation implemented

Tests check geometry/capacity, charge and reverse-flow discharge, per-step
energy conservation, exact long-step wall cooling, pressure-drop ordering,
heat-transfer correlation trends, time-step convergence against an analytical
one-node quasi-steady Schumann limit, axial node-count sensitivity, quartz
transition warnings, over-temperature status and invalid inputs.

These tests verify implementation consistency and limiting cases. They do not
prove accuracy against a commercial sand battery or laboratory rig.

## Independent literature references

- Hänchen, Brückner & Steinfeld (2011), *High-temperature thermal storage
  using a packed bed of rocks – Heat transfer analysis and experimental
  validation*, Applied Thermal Engineering 31, 1798–1806,
  DOI: 10.1016/j.applthermaleng.2010.10.034. This study formulates unsteady
  1D two-phase energy balances and validates against a pilot packed bed.
- Opitz & Treffinger (2014), *Packed bed thermal energy storage model –
  Generalized approach and experimental validation*, Applied Thermal
  Engineering 73, 245–252, DOI: 10.1016/j.applthermaleng.2014.07.057.
- Alonso & Rojas (2022), *Air-solid packed-beds for high temperature thermal
  storage: practical recommendations for predicting their thermal behaviour*,
  Applied Thermal Engineering 202, 117835,
  DOI: 10.1016/j.applthermaleng.2021.117835.
- Schlipf et al. (2015), *Using Sand and other Small Grained Materials as Heat
  Storage Medium in a Packed Bed HTTESS*. The quartz gravel/silica sand
  comparison is a qualitative material/thermocline reference, not a directly
  transferable calibration data set.

## Important limitations and next validation gate

This is a screening model. It assumes constant material and air properties,
uniform packing, fixed void fraction, fixed flow direction per step, uniform
node properties, and no radial temperature gradient. The gas phase is
quasi-steady within a step. The cylindrical external area is distributed
uniformly across solid nodes.

Not yet represented: temperature-dependent heat capacity/conductivity, axial
solid conduction, effective bed conductivity, particle radiation, particle
internal temperature gradients, moisture, dust, channeling, settling, particle
breakage, chemical reactions, thermal bridges, vessel stress, expansion,
seals, pressure relief, fire protection or controls.

Ergun pressure drop assumes a reasonably uniform packed bed. Fan estimates
exclude ducts, filters, bends, heater and heat-exchanger losses. Select a real
blower from its pressure/flow curve, not this ideal estimate.

Quartz has an alpha-beta transition near 573 °C. Above the warning threshold,
repeated thermal cycling and material degradation require specific
experimental evidence. This warning is not a safety certification or a claim
that ordinary pool-filter sand is suitable for high-temperature service.

**Experimental validation is still open.** No digitized raw temperature-time
data set for a matching quartz-sand/air test rig is bundled yet. The analytical
one-node limit is a mathematical benchmark, not experimental validation.


## Heating architecture and equipment catalogue

See [`SAND_BATTERY_HEATING_ARCHITECTURES.md`](SAND_BATTERY_HEATING_ARCHITECTURES.md) for the documented closed-loop hot-air reference arrangement, alternative heater/exchanger architectures, industrial element families, source-backed dimensions, derived power examples, catalogue fields and safety boundaries. The catalogue distinguishes manufacturer data from derived estimates and generic archetypes.
