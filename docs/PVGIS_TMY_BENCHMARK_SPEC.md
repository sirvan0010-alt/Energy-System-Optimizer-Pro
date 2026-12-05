# PVGIS TMY benchmark fixture — specification

**Status:** implemented for the initial PVGIS 6 TMY retrieval and parser; two archived fixtures are available. The broader pvlib/SAM comparison remains pending.  
**Date:** 2026-12-05  
**Branch:** `feat/multi-technology-storage-core`

## Objective

Create one frozen, offline, hourly weather fixture for the first real PV comparison between SAM/PySAM and BREOS. The benchmark must not call PVGIS during test execution. Both engines must receive the same source observations and explicit timestamp/units mapping.

## Reference site

Use a documented point in Prostějov, Czech Republic, as a representative demo location (not the user's private GPS position):

- Latitude: 49.47° N (approximate city-centre coordinate)
- Longitude: 17.11° E (approximate city-centre coordinate)
- Elevation: retrieve from PVGIS response and preserve as metadata; do not guess it.
- Timezone: Europe/Prague for display and local solar interpretation; retain source timestamps and irradiance offset separately. Do not silently convert timestamps or apply DST to the 8,760-row TMY.

The coordinates are an initial benchmark point, not a roof survey. No local shading or horizon profile is implied.

## Source and retrieval

Preferred initial source: European Commission Joint Research Centre PVGIS 6 TMY endpoint:

`GET https://photovoltaic-geographical-information-system.ec.europa.eu/api/v6/meteorological/typical-meteorological-year`

Use the official OpenAPI parameter `irradiance_source=ERA5` for the primary comparison fixture; the default `SARAH-3` source is also archived as a secondary comparison. The API's `irradiance_source` parameter is the actual selector (not legacy `raddatabase` or guessed `radiation_database` names). PVGIS 6.0.2 is currently identified as beta, so exact raw responses must be archived and never regenerated implicitly during CI.

Record:
- full request URL and query parameters;
- retrieval UTC timestamp;
- API version and OpenAPI schema version/hash;
- location and returned elevation;
- selected `irradiance_source` value (the fixed meteorological series are returned by the TMY endpoint);
- method/weighting if configurable;
- selected source year for each month;
- returned irradiance time offset and its definition;
- raw response file and SHA-256;
- parser/normalizer version and normalized fixture SHA-256.

PVGIS documentation warns that timestamps and irradiance source times are not necessarily identical. Its TMY output includes global horizontal, direct horizontal, diffuse horizontal, direct normal irradiance, dry-bulb temperature, wind velocity, wind direction, pressure and downwelling thermal radiation. The current API release notes describe an explicit irradiance `time_offset`; preserve it and do not assume all series are centred on the same instant. The retrieved 2026-12-05 default SARAH-3 and explicit ERA5 Prostějov responses both demonstrated source-year changes at month boundaries. The SARAH-3 fixture has 23 nulls each in GHI, direct horizontal and diffuse horizontal irradiance; the ERA5 fixture has no nulls in the fixed series and is the primary PV model input. Both raw payloads and SHA-256 manifests are archived under `data/reference/`.

## Required normalized fixture

Store a raw source artifact plus a normalized CSV/JSON artifact. Each normalized row must include:
- source timestamp string exactly as returned;
- canonical timestamp semantics (source hour, not silently shifted);
- GHI, DNI and DHI in W/m²;
- dry-bulb temperature in °C;
- wind speed in m/s;
- optional pressure and relative humidity with explicit units;
- irradiance time offset in hours as dataset-level metadata;
- missing-data and quality flags.

Exactly 8,760 hourly records are expected for a standard non-leap TMY. PVGIS source timestamp labels can switch historical source year at each month boundary because each TMY month is selected independently. Preserve source timestamps for provenance, but map the ordered month blocks onto a separate synthetic continuous non-leap chronology for simulation. February 29 is omitted. Validate each month block's expected hour count, within-month hourly continuity, month order, source-year metadata, duplicate/missing hours, finite values, physical ranges and unit conversions. Do not treat source-year jumps as missing hours or sort by source year. If the returned TMY does not contain 8,760 records, stop and investigate rather than silently padding or resampling.

## PV test case (PV-A)

Start with one fixed plane, no battery and no load/dispatch:
- DC nameplate: 5.0 kWp;
- tilt: 35°;
- azimuth: 180° (document each engine's convention; do not assume they use the same zero/reference);
- DC/AC ratio target: 1.2;
- inverter nominal AC rating derived explicitly from that ratio;
- inverter efficiency target: 96%;
- fixed, documented aggregate system losses;
- no horizon shading in the first case unless both engines can use the exact same horizon profile.

Before running either engine, create a parameter mapping table. Any parameter not represented equivalently by both models must be marked as a model-scope difference, not filled with an invented value. Preserve each engine's own native defaults only if they are explicitly exported and documented.

Run PV-only first. Compare hourly DC power, inverter input/output, AC power, clipping and annual integrated energy only where corresponding outputs have equivalent definitions. Also report differences caused by transposition, module temperature, spectral/angle-of-incidence corrections, inverter model and timestamp conventions.

## Benchmark acceptance

Do not set a pass threshold after seeing the results. Before the first full run, record:
- exact fixture and parameter hashes;
- output variables and units;
- time alignment rule;
- energy integration convention;
- acceptable numerical energy-balance residual per engine;
- target tolerances for hourly MAE/RMSE and annual energy difference, justified by model differences and available reference data.

A cross-engine comparison is not independent validation. If the engines disagree, classify the cause: input mapping, time alignment, model scope, model implementation, or unresolved. For independent validation, add a third reference (measured system data or a published benchmark with matching assumptions).

## Battery stage (PV-BAT)

Only after PV-A is stable:
1. Disable native automatic battery optimization in the first battery comparison.
2. Supply a prescribed dispatch schedule at a clearly defined electrical boundary.
3. Match battery usable capacity, power limits, SOC window, initial SOC, timestep, temperature and independently sourced efficiency assumptions.
4. Distinguish AC-coupled from DC-coupled energy flows.
5. Compare SOC, charge/discharge energy, losses, clipping, grid import/export and per-step energy balance.
6. Test multiple C-rates and SOC windows; do not infer one-way efficiency from the reference engine's own RTE and call it validation.

## Sources

- JRC PVGIS 6 API: https://photovoltaic-geographical-information-system.ec.europa.eu/api/
- JRC PVGIS API release notes: https://photovoltaic-geographical-information-system.ec.europa.eu/api/release-notes
- JRC PVGIS 6 overview: https://photovoltaic-geographical-information-system.ec.europa.eu/en/about-pvgis-6
- JRC PVGIS TMY documentation: https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/pvgis-typical-meteorological-year-tmy-generator_en

The JRC describes TMY as a typical year assembled from selected monthly periods; it is not an observed single calendar year. PVGIS 6.0.2 is beta as of this specification date. Preserve the exact retrieved bytes and schema.
