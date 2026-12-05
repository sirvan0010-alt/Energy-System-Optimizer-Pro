# PVGIS 6 TMY benchmark — Prostějov reference point

**Status:** live PVGIS 6 response retrieved and raw source archived; offline parser and unit tests added. This is a meteorological fixture, not PV yield validation by itself.

## Retrieval record

- Source: European Commission Joint Research Centre PVGIS 6 API
- Endpoint: `/api/v6/meteorological/typical-meteorological-year`
- Request: `latitude=49.47&longitude=17.11&metadata=true&verbose=1`
- Reference point: 49.47° N, 17.11° E (approximate Prostějov city-centre point; not a private GPS position or roof survey)
- HTTP status: 200
- Retrieved: 2026-12-05
- Raw JSON size: 2,703,750 characters
- Raw JSON SHA-256: `03a137a631855b07a4498dbf17735d6fd4898ec2fa7eb3d2efcf48ed2c178e31`
- Archive: `data/reference/pvgis_tmy_prostejov_2026-12-05/` (five sequential parts plus `manifest.json`)
- Rows: 8,760 hourly records
- First source timestamp: 2015-01-01 00:00:00
- Last source timestamp: 2024-12-31 23:00:00
- Weighting scheme: ISO-TMY
- Finkelstein–Schafer method: ISO-15927-4-ECDF
- Irradiance source time offset: 10:50.6 (650.6 seconds)

### Monthly source years

| Month | Source year |
|---|---:|
| January | 2015 |
| February | 2016 |
| March | 2017 |
| April | 2015 |
| May | 2016 |
| June | 2022 |
| July | 2016 |
| August | 2017 |
| September | 2020 |
| October | 2024 |
| November | 2017 |
| December | 2024 |

## Important timestamp finding

The live response does **not** contain one continuous calendar year in its source timestamp labels. PVGIS constructs a TMY by selecting a representative month from a different historical source year. The source year switches at month boundaries, but the selected month blocks still form 8,760 hourly records and February 29 is omitted.

Therefore:
- preserve source timestamps for provenance;
- construct a separate synthetic continuous chronology for simulation;
- do not sort by source year;
- do not treat source-year jumps as missing hours;
- do not apply the irradiance time offset to temperature/wind or shift every series;
- do not apply Europe/Prague DST to the 8,760 source intervals.

The parser stores source timestamps and a canonical 2001 non-leap TMY timeline separately. It validates each month block against its calendar length and source-year metadata.

## Series and units

| PVGIS field | Normalized field | Unit |
|---|---|---|
| global_horizontal_irradiance | ghi_w_m2 | W/m² |
| direct_horizontal_irradiance | direct_horizontal_w_m2 | W/m² |
| diffuse_horizontal_irradiance | dhi_w_m2 | W/m² |
| direct_normal_irradiance | dni_w_m2 | W/m² |
| dry_bulb_temperature | temperature_c | °C |
| wind_velocity | wind_speed_m_s | m/s |
| wind_direction | wind_direction_deg | degrees clockwise from north |
| surface_pressure | pressure_pa | Pa |
| surface_thermal_radiation_downwards | downwelling_thermal_radiation_w_m2 | W/m² |

## Parser

`eso/pvgis.py` is an offline parser; it does not fetch the network resource. It validates required series, identical source timestamps, month blocks, source-year metadata, finite numeric values, physical ranges and the irradiance offset. It preserves null samples and reports their indices instead of silently imputing them. The live fixture contains 23 null values each in GHI, direct horizontal and diffuse horizontal irradiance, all at the same indices; DNI has no nulls. Unit tests cover year switches, invalid month boundaries, missing series, null preservation, invalid values and the full archived fixture.

## Benchmark interpretation and remaining work

A TMY is a representative year assembled from selected monthly periods, not a continuous observed year. It is suitable for first-pass PV and annual-energy comparisons, but not multi-year resilience or correlated extreme-weather tests.

- [x] Archive exact raw response in five ordered parts and record SHA-256 manifest.
- [ ] Reconstruct archived parts and run parser against the full payload in CI; freeze normalized fixture.
- [ ] Run pvlib and SAM PVWatts on identical weather and explicit parameter mappings.
- [ ] Add independent analytical PV cases and pre-register acceptance tolerances.
- [ ] Fetch a separate multi-year chronology for off-grid resilience.

## Primary sources

- [PVGIS 6 API](https://photovoltaic-geographic-information-system.ec.europa.eu/api/)
- [PVGIS API release notes](https://photovoltaic-geographic-information-system.ec.europa.eu/api/release-notes)
- [JRC TMY documentation](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-typical-meteorological-year-tmy-generator_en)
