# Temperature-dependent enthalpy in the packed-bed solver

## Status

Implemented on branch `feat/sand-enthalpy-node-integration` as an opt-in material model. The legacy constant-`cp` path remains available for backward compatibility.

## Numerical treatment

When `SandBedSpec.heat_capacity_curve` is supplied, every axial solid node stores energy using the material-specific enthalpy function (h(T)), rather than a constant heat capacity:

- Air-to-solid heat transfer updates node enthalpy and then inverts (h(T)) to recover node temperature.
- Wall-loss calculations use the enthalpy difference between the post-exchange and post-loss node states.
- Stored energy and the interval energy-balance residual are evaluated from enthalpy relative to the configured ambient reference temperature.
- The cp(T) dataset is bounded. The solver rejects configurations whose ambient, initial or maximum solid temperature is outside the material dataset. It never silently extrapolates.

The constant-cp configuration remains the default unless a curve is explicitly supplied. This prevents a synthetic or generic quartz curve from being silently treated as a certified property dataset for pool-filter sand.

## Important limits

This change integrates cp(T) into the axial-node air packed-bed solver. It does not yet convert the separate embedded-tube and protected-direct-heater solvers in `eso/sand_heating.py`, nor does it provide a complete multi-module thermal plant. Those are follow-up integration tasks.

The numerical model remains a reduced-order screening model. A closed energy balance verifies numerical bookkeeping, not physical accuracy. Material-specific measured data and experimental comparison are still required.
