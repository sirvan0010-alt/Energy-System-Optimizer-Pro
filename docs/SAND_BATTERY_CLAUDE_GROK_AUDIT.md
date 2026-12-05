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


---

# Consolidated audit findings and remediation status — 2026-12-05

Two independent reviews were received. Grok returned PASS WITH BLOCKERS. Claude returned FAIL for the transient solver and PASS WITH BLOCKERS for sizing. Claude noted that it had not received the PR diff, tests or audit brief and referred to `sand_design.py`; the actual branch module is `eso/sand_sizing.py`. This limits its coverage of repository context, but its numerical-instability finding is directly testable and was reproduced as a valid defect in the explicit update scheme.

## Findings and status

| Finding | Consolidated interpretation | Remediation status |
|---|---|---|
| Coarse-step air/solid overshoot | Confirmed numerical defect: explicit exchange could move a solid node beyond inlet-fluid temperature | FIXED in packed-bed solver with adaptive substeps; regression tests added |
| Coarse-step tube/solid overshoot | Same explicit-update defect in embedded-tube solver | FIXED with adaptive substeps; regression test added |
| Energy residual not independent | Residual is an accounting closure using the same update terms; it cannot prove the temperature solution is physical | DOCUMENTED; monotonic temperature-bound tests added |
| Zero-flow electric air heater | A zero-flow interval previously raised instead of safely inhibiting heater output | FIXED; reports NO_FLOW_HEATER_INHIBITED |
| Excessive Ergun pressure drop | Text-only warning was insufficient | FIXED with configurable 5 kPa default status in simulation and sizing |
| Wakao correlation outside stated Re range | Automatic extrapolation is not accepted without an independent h value | FIXED by requiring explicit h outside Re 15–8500 |
| Quartz alpha-beta transition | Warning alone was insufficient for a high-temperature silica/quartz scenario | FIXED with explicit research override at >=550 °C |
| User utilization factor | It is an assumption, not transiently proven deliverable capacity | OUTPUT RENAMED to user_derated_capacity; legacy alias retained |
| Bed-only fan power | It must not be interpreted as total system fan power | OUTPUT LABELLED bed-only; external losses remain excluded |
| Particle sphericity | Spherical-particle assumption can understate pressure loss for irregular sand | EXPLICIT INPUT ADDED; Ergun and area estimates adjusted |
| Charge versus discharge sizing | Heater input must follow charge power; the two flow directions need separate estimates | FIXED with separate charge/discharge power, airflow, pressure drop and fan estimates |
| Direct-heater sheath limit | Uniform energy addition could exceed sheath temperature over a long step | FIXED with hottest-node exponential transfer bound |
| Embedded-tube upstream energy | Tube architecture does not model energy/electricity used to heat the fluid | DOCUMENTED as excluded from electrical-input comparisons |

## Remaining blockers

These items are not claimed as fixed:

1. No experimental validation against a digitized packed-bed temperature-position-time data set.
2. Air and sand properties remain constant with temperature.
3. No axial or radial solid conduction, radiation, channeling, settling, particle fracture or moisture model.
4. The default particle sphericity remains 1.0 until the user supplies a measured or justified value.
5. The Wakao-style correlation and Ergun equation still require validation for the exact media, packing and operating temperatures.
6. Protected direct heating still uses a simplified uniform axial heat distribution; local sheath/solid fields are not resolved.
7. Embedded-tube heat transfer still uses a user-supplied overall U value; local fluid-side and radial-bed resistances are not calculated.
8. The element catalogue surface-loading values are not validated ratings for a heater immersed in or coupled to sand.
9. Fan estimates still exclude ducts, filters, manifolds, bends, heater and heat-exchanger pressure losses.
10. The sizing model uses user-supplied air temperature changes and a user derating factor; it does not calculate deliverable heat above a minimum outlet-temperature threshold.
11. The packed-bed solver is not integrated into whole-system dispatch. The legacy lumped store remains in dispatch.

## Current software verification

Remediation branch: `fix/sand-battery-audit-remediation`

Code head with all implemented remediations: `989372169913d757c18aabc04367c2fb18253ee5`

GitHub Actions on that code head: **112 tests passed; Ruff lint passed**. Subsequent commits only update audit and terminology documentation.

This verifies software regression cases only. It is not experimental validation, equipment qualification, a safety assessment or construction approval.


## Follow-up audit remediation — second-round Claude findings

Follow-up review of snapshot `45902cccd67e3dea99e6241d1e517bd277002594`
confirmed that the sizing warning used the maximum charge/discharge pressure
drop, while the result status checked discharge pressure only. The sizing
status now uses the same maximum, with a regression case where only the charge
side exceeds the configured limit.

The Ergun regression suite now checks the explicit sphericity factors in both
the viscous (`1 / phi^2`) and inertial (`1 / phi`) terms. The Reynolds-number
definition is documented as based on superficial velocity and without a
sphericity correction.

For automatic Wakao-style heat transfer, an interval outside `15 <= Re_p <=
8500` is no longer allowed to abort the complete chronological simulation.
It is marked `OUT_OF_MODEL_RANGE`, air/solid exchange is not calculated for
that interval, and a diagnostic is added. The interval is therefore
unevaluated, not evidence of zero real heat transfer. This is intentionally
conservative and does not replace a validated low-Re correlation.

Spatial convergence remains an open limitation. Energy convergence alone is
not sufficient; outlet-temperature history and thermocline resolution must be
checked across node counts. The default 20 nodes remains a screening default,
not a generally converged setting. No dispatch integration or experimental
validation is claimed by this follow-up.
