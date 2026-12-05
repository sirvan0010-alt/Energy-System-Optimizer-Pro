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
