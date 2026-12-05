# PV generation model (pvlib PVWatts)

**Status:** first fixed-plane PV generation simulator implemented. Independent SAM comparison, shading and full product-specific parameterization are still pending.

## API

- `PVSystemSpec`: location, DC nameplate kWp, AC nameplate kW, tilt/azimuth, PVWatts temperature coefficient, inverter efficiencies, albedo, aggregate DC loss fraction and SAPM cell-temperature coefficients.
- `simulate_pv_pvwatts(tmy, spec)`: consumes a parsed `PvgisTmy` and returns an hourly DataFrame plus annual AC/DC energy, specific yield, AC capacity factor, clipped-hour count and pvlib version.

The project pins `pvlib==0.16.1` for reproducibility. The simulator uses pvlib solar position, configurable Hay-Davies or Perez plane-of-array transposition, configurable SAPM or SAM-NOCT cell temperature, PVWatts DC and PVWatts inverter models. Defaults remain Hay-Davies + SAPM; Perez + NOCT-SAM is available for cross-engine comparisons.

## Time semantics

PVGIS TMY source timestamps can switch historical year at month boundaries. The parser creates a separate synthetic non-leap UTC timeline for simulation. The signed PVGIS irradiance `time_offset` is applied **only** to the solar-position timestamps used for irradiance geometry; it is not applied to ambient temperature, wind or the main TMY interval index.

The ERA5 Prostějov fixture uses `-30:00.0`, so irradiance geometry is evaluated 30 minutes before the canonical source-hour label. SARAH-3 uses a positive offset and is retained as a secondary source fixture. The PV model rejects null GHI/DNI/DHI/temperature/wind values rather than silently filling them. ERA5 is the first complete benchmark fixture; SARAH-3 remains useful for missing-data behavior tests.

## Model assumptions in v1

- One fixed plane and one inverter.
- Hay-Davies transposition by default, with Perez 1990 selectable for comparison.
- SAPM cell temperature by default with open-rack glass/glass coefficients: a=-3.47, b=-0.0594, deltaT=3 °C.
- Alternative SAM-NOCT cell temperature is selectable: NOCT 49 °C, module efficiency 0.19, transmittance-absorptance 0.9, array height 1, mounting standoff 4 in. These are comparison defaults, not a verified module datasheet or universal rooftop configuration.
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
- both Hay-Davies/SAPM and Perez/NOCT-SAM model paths;
- analytical horizontal-plane identity (POA equals consistent GHI within 0.01 W/m²);
- zero-irradiance night case (POA and AC power zero; NOCT cell temperature equals ambient);
- AC rating/clipping and energy aggregation;
- PVGIS negative irradiance time offset;
- fail-fast behavior for null irradiance;
- invalid system sizing and geometry.

Not yet validated:
- second diagnostic comparison using Perez/NOCT-SAM settings against SAM PVWatts V8; the first Hay-Davies/SAPM baseline differed by -5.31% annual AC energy (pvlib 5,534 kWh vs SAM 5,844 kWh) and is not an accuracy verdict;
- acceptance against independent analytical cases or measured data;
- independent analytical sun-angle/plane-of-array cases;
- measured plant comparison;
- shading, horizon and roof-plane geometry;
- product-specific module/inverter parameters.

## Next steps

1. Explain the remaining ~2% annual difference and hourly peak errors without calibrating pvlib to SAM.
2. Add independent analytical sun-angle and plane-of-array test cases with predeclared tolerances.
3. Add AOI/spectral/shading and roof-plane models only after reference tests.
4. Add multiple arrays/inverters and product-specific CEC/Sandia parameter sets after catalog provenance is ready.
5. Compare against measured plant data before claiming yield accuracy.

## References

- [pvlib 0.16.1 PVWatts DC](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.pvsystem.pvwatts_dc.html)
- [pvlib 0.16.1 PVWatts inverter](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.inverter.pvwatts.html)
- [pvlib 0.16.1 Hay-Davies/POA irradiance](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.irradiance.get_total_irradiance.html)
- [pvlib 0.16.1 SAPM cell temperature](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.temperature.sapm_cell.html)
