# PV generation model (pvlib PVWatts)

**Status:** first fixed-plane PV generation simulator implemented. Independent SAM comparison, shading and full product-specific parameterization are still pending.

## API

- `PVSystemSpec`: location, DC nameplate kWp, AC nameplate kW, tilt/azimuth, PVWatts temperature coefficient, inverter efficiencies, albedo, aggregate DC loss fraction and SAPM cell-temperature coefficients.
- `simulate_pv_pvwatts(tmy, spec)`: consumes a parsed `PvgisTmy` and returns an hourly DataFrame plus annual AC/DC energy, specific yield, AC capacity factor, clipped-hour count and pvlib version.

The project pins `pvlib==0.16.1` for reproducibility. The simulator uses pvlib solar position, Hay-Davies plane-of-array transposition, SAPM cell temperature, PVWatts DC and PVWatts inverter models.

## Time semantics

PVGIS TMY source timestamps can switch historical year at month boundaries. The parser creates a separate synthetic non-leap UTC timeline for simulation. The signed PVGIS irradiance `time_offset` is applied **only** to the solar-position timestamps used for irradiance geometry; it is not applied to ambient temperature, wind or the main TMY interval index.

The ERA5 Prostějov fixture uses `-30:00.0`, so irradiance geometry is evaluated 30 minutes before the canonical source-hour label. SARAH-3 uses a positive offset and is retained as a secondary source fixture. The PV model rejects null GHI/DNI/DHI/temperature/wind values rather than silently filling them. ERA5 is the first complete benchmark fixture; SARAH-3 remains useful for missing-data behavior tests.

## Model assumptions in v1

- One fixed plane and one inverter.
- Hay-Davies transposition from GHI/DNI/DHI.
- SAPM cell temperature with default open-rack glass/glass coefficients: a=-3.47, b=-0.0594, deltaT=3 °C. These are a screening default, not a universal rooftop value; the user must select appropriate parameters for actual mounting/module construction.
- PVWatts v5 DC model with `gamma_pdc` default -0.004 / °C.
- PVWatts inverter with nominal efficiency default 96%; inverter DC input limit is derived from AC nameplate divided by nominal efficiency.
- Aggregate `dc_system_loss_fraction` default 14% is applied on the DC side before the inverter.
- POA global irradiance is used as effective irradiance: no explicit AOI, spectral, horizon or row-to-row shading correction yet.
- Hourly AC power is treated as representative power for the one-hour interval; interval energy is kW × 1 h.
- No degradation, snow, soiling breakdown, availability, DC wiring model, multi-orientation arrays, multiple inverters, MPPT/string constraints or inverter reactive-power behavior.

The model is an engineering screening calculation, not a certified yield guarantee or electrical design.

## Validation

Tests cover:
- full 8,760-hour ERA5 fixture simulation;
- AC rating/clipping and energy aggregation;
- PVGIS negative irradiance time offset;
- fail-fast behavior for null irradiance;
- invalid system sizing and geometry.

Not yet validated:
- SAM PVWatts on identical ERA5 data and identical parameter mappings;
- independent analytical sun-angle/plane-of-array cases;
- measured plant comparison;
- shading, horizon and roof-plane geometry;
- product-specific module/inverter parameters.

## Next steps

1. Compare ESO/pvlib with SAM PVWatts using the same archived ERA5 input, hourly interval convention, tilt, azimuth, DC/AC ratio and loss assumptions.
2. Explain all model differences and define acceptance tolerances before calibration.
3. Add AOI/spectral/shading and roof-plane model only after reference tests.
4. Add multiple arrays/inverters and product-specific CEC/Sandia parameter sets after catalog provenance is ready.

## References

- [pvlib 0.16.1 PVWatts DC](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.pvsystem.pvwatts_dc.html)
- [pvlib 0.16.1 PVWatts inverter](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.inverter.pvwatts.html)
- [pvlib 0.16.1 Hay-Davies/POA irradiance](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.irradiance.get_total_irradiance.html)
- [pvlib 0.16.1 SAPM cell temperature](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.temperature.sapm_cell.html)
