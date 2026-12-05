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
distribution. Particle sphericity is now an explicit input (default 1.0,
meaning spherical particles); Ergun viscous and inertial terms and estimated
particle surface area are adjusted for non-spherical particles. A measured
sphericity or validated equivalent diameter is still required for real sand.
Density (2650 kg/m³) and specific heat (0.84 kJ/kg/K) are
screening defaults. Real design requires supplier data or measurements over
the actual temperature range.

## Calculations

- Packed-bed bulk density, volume, cross-section and equivalent cylinder
  diameter from mass, particle density, void fraction and bed height.
- Ideal sensible heat capacity.
- Air-to-solid heat transfer per axial node, with adaptive internal substeps limiting
  the explicit node exchange fraction to 0.20 per substep (maximum 10,000 substeps).
- Automatic Wakao-style heat-transfer correlation is rejected outside the stated
  particle-Reynolds interval 15–8500; the caller must provide an independently
  justified heat-transfer coefficient for extrapolative operating points.
- Automatic particle convection estimate using a Wakao-style correlation:
  `Nu = 2 + 1.1 Re^0.6 Pr^(1/3)`; a fixed h value can be supplied instead.
- Charging and discharging with selectable flow direction (+1 / -1).
- Node temperatures, outlet-air temperature and signed heat transfer.
- First-order external wall heat losses integrated exponentially to avoid
  explicit-Euler overshoot in long no-flow steps.
- Ergun packed-bed pressure-drop estimate and bed-only fan electrical input (Δp·V̇/η).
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

Ergun pressure drop assumes a reasonably uniform packed bed and uses the
user-supplied particle sphericity (default 1.0). The default therefore remains
a spherical-particle assumption. A configurable 5 kPa default pressure-drop
limit is exposed as `PRESSURE_DROP_EXCESSIVE` in simulation and sizing
results; it is a screening rejection threshold, not a universal equipment
limit. Fan estimates exclude ducts, filters, bends, heater and heat-exchanger
losses. Select a real blower from its pressure/flow curve, not this ideal
estimate.

Quartz has an alpha-beta transition near 573 °C. The model requires an explicit
`allow_quartz_transition_override=True` acknowledgement when the configured
maximum solid temperature reaches 550 °C. This is only an explicit research
override, not a safety approval or evidence that ordinary pool-filter sand is
suitable for high-temperature service.

**Experimental validation is still open.** No digitized raw temperature-time
data set for a matching quartz-sand/air test rig is bundled yet. The analytical
one-node limit is a mathematical benchmark, not experimental validation.


## Heating architecture and equipment catalogue

See [`SAND_BATTERY_HEATING_ARCHITECTURES.md`](SAND_BATTERY_HEATING_ARCHITECTURES.md) for the documented closed-loop hot-air reference arrangement, alternative heater/exchanger architectures, industrial element families, source-backed dimensions, derived power examples, catalogue fields and safety boundaries. The catalogue distinguishes manufacturer data from derived estimates and generic archetypes.


## Audit remediation note (2026-12-05)

The independent Claude/Grok review identified a coarse-time-step instability in
the explicit air/solid and tube/solid exchange updates. Both transient solvers
now use adaptive internal substeps. The interval outlet temperature is reported
as an energy-consistent time average. Regression tests enforce that a solid node
does not cross the inlet-fluid temperature in a single monotonic exchange step.

The electric hot-air heater now inhibits electrical output when mass flow is
zero and reports `NO_FLOW_HEATER_INHIBITED`. Sizing reports a
`PRESSURE_DROP_EXCESSIVE` status above its default 5 kPa packed-bed-only
pressure-drop limit. Sizing output explicitly labels fan power as bed-only and
the capacity derating as a user-supplied sensible-heat estimate, not transiently
deliverable heat.

These changes are software safeguards. They do not add radial gradients,
temperature-dependent properties, axial conduction, measured sphericity,
heater sheath field modelling, or experimental validation.


## Interpretation of the energy-balance residual

The reported per-step residual is an internal accounting closure: air-side heat,
wall loss and the stored-energy change are calculated from the same numerical
exchange update. A small residual is useful for detecting bookkeeping or
sign errors, but it is **not an independent validation of the temperature
solution** and cannot detect a thermodynamically impossible overshoot by
itself. The separate monotonic-temperature regression tests and time-step
convergence checks are therefore required. Experimental reference data remain
necessary to validate predictive accuracy.


## Sizing outputs: charge versus discharge

The sizing screen now accepts separate `charge_power_kw_th` and
`discharge_power_kw_th`, plus separate air temperature changes for each
direction. It calculates charge and discharge air mass flow, packed-bed
pressure drop and bed-only fan power independently. Heater electrical input
is based on the charge thermal power, not the discharge target. If charge
power is omitted, the screen temporarily assumes it equals discharge power
and explicitly reports that assumption.

The 5 kPa default pressure-drop rejection status is applied to the larger of
the charge and discharge packed-bed pressure drops. The air temperature
changes remain user-supplied screening assumptions; the sizing screen does not
predict them from a transient cycle.


## Correlation range and unsupported operating intervals

The automatic Wakao-style heat-transfer estimate uses particle Reynolds number
based on **superficial bed velocity**:

`Re_p = rho_air * u_superficial * d_p / mu_air`.

Particle sphericity is not included in this Reynolds-number definition. It is
used separately in the Ergun pressure-drop terms and the estimated particle
surface area. This is an explicit modelling convention, not a correction for
irregular-particle flow physics.

When automatic-correlation operation is outside the configured screening
interval `15 <= Re_p <= 8500`, the affected time interval is returned with
status `OUT_OF_MODEL_RANGE`. The chronology continues, but air/solid heat
exchange is **not simulated** for that interval; outlet temperature is left at
the inlet temperature and the interval must be treated as unevaluated, not as
zero physical heat transfer. Wall losses and bed-only fan estimates are still
calculated. Supply an independently justified heat-transfer coefficient or
revise the operating point if a quantitative result is required. This behavior
prevents an unsupported extrapolation from aborting an annual simulation or
silently producing a fabricated heat-transfer estimate. The returned
simulation also exposes `air_solid_exchange_complete` and
`out_of_model_range_step_indices`. When completeness is false,
`total_air_heat_to_solid_kwh_th` is only the sum of evaluated intervals and
must not be treated as a complete cycle/year energy total. Downstream
optimisation must reject or explicitly label such a result as incomplete rather
than interpreting the skipped interval as physically zero transfer.

The axial node count is a spatial-resolution parameter, not a guarantee of
convergence. Users must perform a node-resolution study on outlet-temperature
history and thermocline position/width, as well as total energy. Similar energy
totals alone do not demonstrate convergence of outlet temperature or useful
heat above a temperature threshold. The default 20-node setting is a screening
default and is not certified as converged for every geometry and operating
profile.


## Reproducible spatial grid-refinement study

Run `python scripts/sand_convergence_study.py` (also executed by CI). The
script compares 20, 40, 80, 160, 320, 400 and 500 axial nodes for one fixed
0.5-hour charge-only case. It compares the complete outlet-temperature history,
the final stored sensible energy, the interpolated final axial temperature
profile, and 10–90% thermocline width/centroid. The charge-only snapshot is
intentional: a longer charge case that saturates the bed and flattens the final thermocline would make
final stored-energy differences nearly zero and conceal spatial errors.

The 500-node case is a numerical reference grid, not an analytical solution,
an asymptotically proven limit or experimental truth. A single operating point
does not establish convergence for other geometries, particle sizes, flow
rates, inlet schedules or time steps. Inspect the reported temperature-profile
and outlet errors before choosing a node count; energy agreement alone is not
sufficient. The study is a numerical diagnostic, not validation of the
underlying heat-transfer correlation.
