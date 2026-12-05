# Wind generation model

**Status:** first transparent chronological screening model implemented; site assessment and reference validation pending.

## Model boundary

The wind module converts a measured wind-speed time series into electrical generation using a manufacturer- or test-source power curve. It is technology-neutral and does not invent a generic turbine curve.

The current model supports:
- one or more identical turbines;
- wind-speed measurements at hub height or extrapolation from a known measurement height;
- configurable power-law shear exponent;
- piecewise-linear interpolation of the turbine electrical power curve;
- cut-in and cut-out behavior;
- per-interval availability and downstream cable/transformer loss;
- chronological energy, peak power and capacity factor outputs.

Python API: `WindTurbineSpec` and `simulate_wind_generation()` in `eso/wind.py`.

## Required inputs

- timestamped wind-speed series in m/s (the core function currently accepts values in order; caller must preserve timestamps and metadata);
- measurement height and turbine hub height in metres;
- shear exponent when extrapolating between heights;
- manufacturer/test power curve as (wind speed m/s, electrical output kW) points;
- rated power, cut-in, rated and cut-out speeds;
- optional turbine count, availability and downstream electrical loss.

The power curve must represent electrical output at the turbine terminals. Do not apply turbine aerodynamic, gearbox or generator efficiency a second time. Downstream loss is reserved for cabling/transformer losses.

## Physical interpretation and limitations

- The power-law height correction is a screening approximation. Real wind shear depends on terrain roughness, atmospheric stability, obstacles and direction. A single exponent is not a site survey.
- Piecewise-linear interpolation approximates the supplied power curve; it does not model blade aerodynamics.
- The current cut-out behavior sets output to zero at/above cut-out. Restart hysteresis, gust shutdown and control state are not yet represented.
- No air-density correction, turbulence/intensity correction, wake interaction, directional sector model, icing, noise, structural loads, foundation, grid-code behavior or extreme-wind survival model is included.
- Availability is a user-supplied scalar per interval; no maintenance/fault model is inferred.
- Capacity factor is calculated against rated fleet power over the simulated intervals. It is not a prediction unless the wind series and power curve are representative.
- Annual average wind speed or Global Wind Atlas pixels alone are not sufficient for bankable or residential turbine sizing.

## Site assessment requirements

A credible site study needs multi-year wind chronology or on-site measurements at a documented height, terrain/obstacle/direction context, proposed hub height, turbulence exposure, setbacks, noise and planning constraints. A map resource layer is screening only. Validate local permitting, aviation, protected-area and grid-connection constraints separately.

## Next implementation stages

1. Add timestamp-aware weather/resource adapter and provenance metadata.
2. Add wind-direction sectors and obstacle/roughness-aware height correction only with defensible inputs.
3. Add density correction and turbine operating-state/hysteresis model against manufacturer documentation.
4. Integrate wind output with PV, electrical loads, battery, grid import/export and outage dispatch.
5. Add multi-year low-wind resilience analysis and candidate turbine sizing.
6. Benchmark against independent manufacturer power-curve points and a documented reference dataset.

This module is a preliminary simulator, not a certified turbine yield assessment or structural/electrical design.
