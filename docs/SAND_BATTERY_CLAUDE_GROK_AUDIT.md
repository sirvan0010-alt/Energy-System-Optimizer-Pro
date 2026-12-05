# Independent technical audit brief — sand battery

Use this brief independently in Claude and Grok. Review the repository branch
and pull request diff, not just this document. Current review branch:
feat/sand-sizing-validation-audit. The packed-bed implementation is also in
eso/sand_battery.py and eso/sand_heating.py.

## Objective

Perform a skeptical, engineering-grade review of the complete sand-battery
subsystem. Find incorrect physics, dimensional mistakes, unstated assumptions,
numerical instability, misleading outputs, unsafe interpretations and
integration hazards. Do not praise the implementation unless a claim is
supported by a calculation or test.

## Scope

Inspect at minimum:

- eso/sand_battery.py: geometry, material presets, packed-bed energy equations,
  air-solid heat transfer, Wakao-style correlation, Ergun pressure drop, fan
  power, wall losses, flow reversal, status and energy residual.
- eso/sand_heating.py: protected direct heating, electric hot-air heating,
  embedded tube model, heat-exchanger transfer, pressure losses, auxiliary
  power, catalogue provenance and comparison helper.
- eso/sand_sizing.py: capacity-to-mass sizing, bulk density, cylinder geometry,
  airflow, pressure drop, fan power and heater input.
- Tests and docs under tests/test_sand_*.py and docs/SAND_BATTERY_*.md.
- Relationship to the legacy lumped store and whole-system dispatch. Do not
  assume the packed-bed solver is already correctly integrated into dispatch.

## Required technical checks

1. Dimensional analysis: verify every equation and unit conversion. Pay
   special attention to kWh/kJ/J, kg/s, m3/s, Pa, W, kW, surface area and
   heat-transfer coefficients.
2. Conservation laws: independently derive air-to-solid heat transfer, wall
   loss, stored-energy change and residual. Check signs during charging and
   discharge, and test whether the reported residual can conceal a bug.
3. Geometry and porosity: verify particle density, bulk density, void fraction,
   packed volume, bed cross-section and vessel diameter. Check whether vessel
   dimensions omit wall/insulation thickness and internals.
4. Packed-bed physics: assess the 1D Schumann-style approximation,
   quasi-steady gas assumption, node discretization, thermocline smearing,
   axial/radial conduction, radiation, particle internal gradients, channeling,
   packing and temperature-dependent properties.
5. Heat transfer: check the precise validity domain and definitions for the
   Wakao correlation, Reynolds and Prandtl numbers, superficial/interstitial
   velocity, particle surface area, particle sphericity and gas properties.
   Identify where extrapolation is being used.
6. Pressure drop and fan: independently recalculate Ergun pressure drop.
   Verify velocity convention, particle-size definition, void fraction,
   density assumptions, fan efficiency and whether external losses are omitted.
7. Heater architectures: check direct protected elements, hot-air heater and
   embedded tubes for physically consistent boundaries, heat-transfer areas,
   U-values, fluid-side coefficients, pressure drops, limits and energy
   accounting. Identify double counting and omitted parasitic loads.
8. Material and temperature: assess quartz/silica properties, alpha-beta
   transition near 573 C, thermal cycling, contamination, moisture, dust,
   grain fracture, sintering/agglomeration and whether preset values are
   traceable to real supplier data.
9. Sizing: independently calculate at least three examples spanning small,
   medium and large storage. Confirm whether sizing means ideal, estimated
   usable or actually deliverable heat. Quantify utilization-factor and
   outlet-temperature-threshold effects.
10. Safety and engineering boundaries: identify hazards and missing protections
    for hot solids, hot air, dust, fire, insulation, vessel, pressure,
    expansion, electrical heaters, earthing, overtemperature, independent
    cut-outs, sensors, contactors, wiring and controls. Do not turn the
    screening model into construction instructions.
11. Software quality: inspect API consistency, validation, numerical edge
    cases, overflow/underflow, empty profiles, negative/NaN/inf inputs,
    convergence, reproducibility, test coverage and docs/code mismatch.
12. Whole-system integration: specify the correct dispatch adapter contract
    for thermal input/output, temperature constraints, flow, fan electricity,
    charge/discharge direction, state propagation and unmet demand. Explain
    why capacity-only coupling would be misleading.

## Required independent calculations

Show equations and units for at least:

- 500 kg sand, 2 m bed, void fraction 0.40, air mass flow 0.05 kg/s and
  particle sizes 0.6, 1.4 and 3.5 mm: pressure drop and ideal fan power.
- A 100 kWh_th usable store with a 300 K swing and utilization 0.80: required
  sand mass for each material preset.
- An 8 kW_th discharge with 100 K air temperature drop: required air mass
  flow and ideal bed pressure drop for each preset using the sized geometry.
- One charge and one discharge time step: independent energy balance.

State every assumption. If code and independent calculation disagree, identify
which is wrong and why.

## Output format

Return:

A. Executive verdict: PASS, PASS WITH BLOCKERS or FAIL.
B. Critical issues (must fix before merge), each with file/line, evidence,
   impact and proposed correction.
C. Major issues.
D. Minor issues and maintainability.
E. Independent calculation tables with equations and units.
F. Missing tests, including exact suggested test cases.
G. Safety/engineering boundary review.
H. Dispatch integration contract recommendation.
I. Prioritized remediation plan.
J. Claims that cannot be verified without experimental data or manufacturer
   datasheets.

## Rules

- Do not modify the repository or push commits.
- Do not invent measurements, datasheet values, citations or validation data.
- Distinguish confirmed defects from modeling limitations and uncertainty.
- Give exact file paths and line numbers where possible.
- If conclusions depend on a correlation validity range, cite the original
  paper or a reliable technical source and state the exact definition of Re.
- Do not call software tests experimental validation.
- Do not recommend merging while any critical conservation, unit, pressure,
  temperature-limit or safety-boundary issue remains unresolved.
- Be adversarial but technically fair. Independent derivations are mandatory.
