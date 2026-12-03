# Location-based resource and climate assessment

## User experience

Location is a core project input, not an optional advanced field. The guided wizard offers:
1. Enter property address.
2. Search and select a place on a map.
3. Drop a pin / move the pin to the actual building or plot.
4. Enter latitude and longitude manually.
5. Import a location from a project file.

After geocoding, show the selected map pin, formatted location, country, time zone and elevation where available. Require user confirmation before retrieving site-resource data. The user can correct the pin because an address centroid may not represent the roof, wind exposure or water resource.

Never silently access device GPS. Do not infer or store a user's precise location without an explicit action. Offer approximate-location mode and local-only mode. Explain that coordinates are sent to external data providers when online datasets are requested. Allow deletion or replacement of location data in the project.

## Site geometry and constraints

Ask progressively for:
- Roof planes: azimuth, tilt, usable area, roof type, obstacles and shading.
- Ground-mountable area, slope, orientation and soil / access constraints.
- Building footprint, height and nearby obstructions.
- Wind turbine hub height, rough terrain category, nearby buildings/trees, setbacks and noise limits.
- Watercourse details only if user says a water resource exists: measured seasonal flow, gross/net head, ecological flow, intake/penstock route and legal status.
- Plant-room, tank, battery and equipment-space limits.
- Protected areas, planning constraints and local restrictions, with source and verification date.

Map layers are screening aids, not engineering surveys. The app must label estimated boundaries and restrictions as unverified until confirmed.

## Climate and resource datasets

Each data adapter returns normalized time series and metadata:
- latitude / longitude and elevation;
- timezone and timestamp convention;
- units and temporal resolution;
- coverage start/end and missing-data flags;
- source name, source URL, retrieval date and license;
- uncertainty / quality flags and transformations applied.

Initial adapters to investigate and validate:
- PVGIS / European Commission JRC: solar irradiation, temperature and PV production inputs.
- ERA5 / Copernicus and national meteorological services: historical weather time series.
- Global Wind Atlas: regional wind screening only; not a bankable or turbine-hub-height site assessment.
- National hydrographic / hydrological authorities: flow and watercourse data where available. User measurements remain necessary for small hydro design.
- National building-climate datasets and design-temperature standards for heat-loss and HVAC design conditions.

Do not hard-code a single provider. Allow user upload of CSV/EPW or other documented formats and add provider adapters behind a stable interface. Check terms, attribution and API limits before implementation.

## Derived outputs

- Solar resource by month and hour; plane-of-array estimate after roof geometry is entered.
- PV production range by array configuration and shading assumption.
- Ambient temperature chronology and heating / cooling design context.
- Wind resource distribution at requested hub height, with uncertainty.
- Coincidence between solar, wind, temperature and demand.
- Multi-year low-resource sequences for off-grid stress tests.
- Preliminary heat-pump operating conditions and defrost / low-temperature considerations when model data supports them.
- Resource suitability map and missing-measurement checklist.

## Acceptance criteria

- The user can confirm or edit the pin before analysis.
- All retrieved time series carry source and coverage metadata.
- Local time, daylight-saving transitions and leap years are handled correctly.
- Missing data is not silently interpolated without a flag.
- A map-level wind or hydro layer is never presented as proof of installable generation.
- The app can run with user-supplied datasets if network access is unavailable.
