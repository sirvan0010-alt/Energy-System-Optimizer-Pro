# Sand battery validation record

## Verification versus physical validation

- Software verification: tests check arithmetic, signs, energy accounting,
  limiting cases, direction reversal, pressure-drop ordering and convergence.
- Analytical benchmark: a one-node quasi-steady air/solid limit has a closed-form
  solution and checks the time integrator.
- Literature comparison: published Schumann/packed-bed studies inform the
  equations and identify relevant effects, but their raw experimental traces
  are not bundled in this repository.
- Experimental validation: NOT YET COMPLETED.

## Automated parameter sweeps

The tests run time steps 0.10, 0.025 and 0.005 h against the analytical
one-node limit and require monotonically decreasing error. They also check
5, 10, 20 and 40 solid nodes, three representative particle diameters, and
both flow directions.

A full validation report should export scenario tables and plots for:
- axial temperature spread and thermocline width;
- charge/discharge thermal power and useful heat above a supply-temperature
  threshold;
- wall losses during active flow and idle periods;
- fan pressure drop, ideal fan power and parasitic electricity;
- sensitivity to particle diameter, void fraction, bed height, mass flow,
  heat-transfer coefficient, node count and time step.

## Reference literature

1. Hänchen, Brückner & Steinfeld (2011), DOI
   10.1016/j.applthermaleng.2010.10.034 — transient 1D two-phase model and
   pilot-scale experimental validation.
2. Opitz & Treffinger (2014), DOI 10.1016/j.applthermaleng.2014.07.057 —
   heterogeneous packed-bed model validated against two literature experiments.
3. Alonso & Rojas (2022), DOI 10.1016/j.applthermaleng.2021.117835 —
   experimental validation and practical modeling recommendations.
4. Schlipf et al. (2015), *Using Sand and other Small Grained Materials as Heat
   Storage Medium in a Packed Bed HTTESS* — qualitative comparison of silica
   sand and quartz gravel.

## Acceptance criteria before whole-system integration

- CI test and lint checks pass.
- Energy-balance residual stays within numerical tolerance.
- Time-step convergence is documented for representative operating cases.
- A reference data set is selected and its licensing/redistribution terms are
  recorded.
- Calibration parameters are separated from measured material properties.
- At least one validation case reports temperature-position-time error metrics
  and uncertainty.
- Model domain and limitations are visible in user-facing reports.

## Illustrative particle-size pressure-drop screen

A reproducible Ergun-equation calculation for 500 kg of sand, a 2.0 m bed,
void fraction 0.40, air density 1.20 kg/m³, air mass flow 0.05 kg/s and fan
efficiency 0.60 gives:

| Representative grain diameter | Pressure drop | Bed-only fan electrical input (η = 0.60) |
|---:|---:|---:|
| 0.6 mm (filter sand) | 27.1 kPa | 1.88 kW |
| 1.4 mm (coarse sand) | 6.10 kPa | 0.424 kW |
| 3.5 mm (silica grit) | 1.45 kPa | 0.101 kW |

The bed geometry is held constant by using the same sand mass, bed height,
particle density and void fraction. The pressure drop is highly sensitive to
particle diameter (the viscous Ergun term scales with 1/dp²). The 0.6 mm case
has particle Reynolds number about 10.5, below the commonly reported lower
range of the Wakao-style heat-transfer correlation, so its h estimate is
flagged as uncertain. These are idealized calculations; the tabulated fan value is Δp·V̇/η and excludes external circuit losses. It is not blower selection
data: real ducts, screens, manifolds, bends, filters, heater cores, non-spherical
grains, size distribution, packing and channeling can materially change the
result.

This comparison is an important early finding: fine pool-filter sand may be
attractive for heat-transfer surface area, but forcing air through it can
impose a substantial fan-energy penalty. The design should compare direct
air-through-bed with indirect heat exchange (e.g. tubes immersed in the solid
bed) before selecting a media grading.

## Whole-system integration gate

The detailed packed-bed solver is intentionally not wired into
`simulate_hybrid` yet. The existing dispatcher represents sand as a lumped
energy bucket (`sand_capacity_kwh_th`, charge/discharge power and fractional
standing loss). The packed-bed solver instead requires, per interval, air
inlet temperature, mass flow, flow direction, fan electricity and a useful
outlet-temperature constraint. Replacing the energy bucket with only the
packed-bed's ideal capacity would conceal these physical constraints.

After experimental validation, integration should introduce an explicit
packed-bed dispatch adapter that coordinates the heat source, air heater or
heat exchanger, blower, flow direction and heat demand. Until then, the legacy
lumped store remains the whole-system dispatch abstraction and the detailed
packed-bed model is an independent engineering simulator.


## Heater and exchanger software verification update

The current branch additionally tests:
- SiC cylindrical element active area and per-element / bank power estimates from selected surface loading;
- electric air-heater thermal output, rated electrical power cap, maximum outlet-air temperature, unmet heat and ideal supply-current calculation;
- coupling of the external air heater to the packed-bed simulation and combined blower pressure-loss accounting;
- protected direct-resistance channel heating with element count, sheath-temperature transfer limit and storage energy-balance closure;
- embedded-tube charge and reverse-flow discharge, tube/manifold/heat-exchanger/fittings pressure losses, auxiliary pump/blower power and energy-balance closure;
- side-by-side execution of protected direct, electric hot-air and embedded-tube arrangements from the same initial bed state.

Current GitHub Actions head `fb92b8af7f2d7acabda0b1f7853ecb367b01684d`: **87 tests passed; Ruff lint passed**. This is software verification only. It does not replace experimental validation, supplier-specific element curves, measured overall U-values, or certified electrical and mechanical design.


## Independent audit regression gates (2026-12-05)

Added regression checks for:
- coarse time steps in air/solid and tube/solid exchange: solid and outlet
  temperatures remain between the initial solid and inlet-fluid temperatures
  for a monotonic single-direction exchange;
- adaptive internal substepping in both transient exchange solvers;
- zero-flow electric air-heater interlock: requested heater power is not
  energized when airflow is zero;
- explicit override required for silica/quartz scenarios reaching 550 °C;
- rejection of automatic Wakao-style correlation extrapolation outside
  particle Reynolds 15–8500 unless the caller supplies an explicit h value;
- sizing status `PRESSURE_DROP_EXCESSIVE` above the default 5 kPa bed-only
  pressure-drop limit and explicit labelling of the fan/capacity estimate scope.

These are regression and guardrail tests, not experimental validation. The
remaining physical-model blockers (temperature-dependent properties,
particle sphericity/size distribution, axial/radial conduction, radiation,
realistic heater field and manufacturer-specific operating curves) remain open.


Further audit regressions added after the initial remediation:
- non-spherical particle sphericity increases Ergun pressure drop and packed
  particle surface area through an explicit input;
- silica/quartz transition guard and sizing override propagation;
- protected direct-heater long-step energy transfer is bounded using the
  hottest solid node and an exponential U·A/C transfer limit;
- separate charging/discharging power, air-flow and bed-only fan estimates;
- heater electrical input is calculated from charging power; omitted charging
  power is explicitly assumed equal to discharge power and reported;
- architecture comparison documentation now states that embedded-tube
  upstream thermal-source energy is not modelled and cannot be compared as
  total electrical input against the two electric-heater architectures.
