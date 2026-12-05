# Packed-bed sand battery model

## Scope

`eso.sand_battery` is the first dedicated transient sand-store model. It is
separate from the legacy lumped `SandStoreSpec` in `eso.storage`, which remains
useful for fast whole-system screening. The new model is a one-dimensional,
Schumann-style air/solid packed-bed approximation with axial solid temperature
nodes and air flowing sequentially through those nodes.

## Material presets

The initial presets are:
- pool-filter quartz sand, nominal particle diameter 0.6 mm (representing a
  0.4–0.8 mm grading);
- coarse silica sand, nominal diameter 1.4 mm (0.8–2.0 mm);
- silica grit, nominal diameter 3.5 mm (2–5 mm).

The nominal particle diameter is a representative value, not a full particle
size distribution. The initial particle density (2650 kg/m³) and specific heat
(0.84 kJ/kg/K) are screening defaults. A real design must replace these with
supplier data or measurements over the actual temperature range.

## Physics and outputs

The model calculates:
- packed-bed bulk density from particle density and void fraction;
- packed volume, cylindrical cross-section and vessel diameter for a selected
  sand mass and bed height;
- ideal sensible-heat capacity;
- air-to-solid heat exchange in each axial node using a per-node effectiveness
  relation;
- node temperatures, air outlet temperature and signed heat transfer;
- first-order external wall heat loss;
- Ergun packed-bed pressure-drop estimate and ideal fan electrical power;
- a per-step energy-balance residual.

Positive `air_heat_to_solid_kwh_th` charges the sand; negative values mean the
sand is heating the air. Fan power is reported as an electrical parasitic load
and must not be subtracted from thermal capacity.

## Important limitations

This is a screening model, not a validated equipment design. It assumes
constant material properties, a uniform bed, fixed void fraction, fixed flow
direction, constant heat-transfer coefficient, ideal gas properties represented
by fixed air values, and no axial solid conduction. It does not model moisture,
dust, channeling, settling, particle breakage, chemical reactions, refractory
layers, thermal bridges, vessel stress, expansion, seals, pressure relief,
fire protection or controls.

Quartz has an alpha-beta transition near 573 °C. Above the warning threshold,
repeated thermal cycling and material degradation require specific experimental
evidence. The software warning is not a safety certification or a claim that
ordinary pool-filter sand is suitable for high-temperature service.

The Ergun equation assumes a reasonably uniform packed bed. Very fine material
can create large pressure drops; the fan estimate is only an ideal fluid-power
screening value and excludes duct, filter, bend, heater and heat-exchanger losses.
The actual blower must be selected from its pressure/flow curve.

## Next validation work

1. Analytical zero-flow and no-wall-loss limits.
2. Grid/time-step convergence and node-count sensitivity.
3. Independent comparison against a pinned packed-bed reference model or
   published experimental data.
4. Material-property curves and particle-size distributions from supplier data.
5. Integration into the whole-system dispatcher only after the standalone model
   passes its validation gates.
