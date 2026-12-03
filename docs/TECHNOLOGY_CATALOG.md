# Technology catalog data policy

The catalog will store technology archetypes and manufacturer-specific products separately.

## Required fields

| Field | Meaning |
|---|---|
| id | Stable unique identifier |
| category | PV, wind, battery, heat pump, thermal store, boiler, EVSE, controller, etc. |
| manufacturer / model | Optional; empty for generic archetypes |
| nominal_power | Numeric value with explicit unit |
| usable_capacity | Numeric value with explicit unit, where relevant |
| performance_data | Curve or map, not a single misleading efficiency where performance varies |
| operating_limits | Temperature, voltage, current, power and environmental limits |
| capex / opex | Currency, date, geography and whether tax/installation is included |
| lifetime / degradation | Assumptions and replacement rules |
| interfaces | Modbus, MQTT, CAN, dry contact, analog I/O, API, etc. |
| source | URL, document reference or user-supplied source |
| source_date | Date the source was accessed or published |
| confidence | measured, manufacturer, official_dataset, literature, estimated |
| uncertainty | Range or note where material |

## Data quality rules

- Never invent product specifications or prices.
- Preserve units and distinguish electrical from thermal power.
- Use performance maps for heat pumps and power curves for wind turbines.
- Record whether costs include installation, VAT, commissioning and grid works.
- Flag discontinued products and regional availability.
- Generic defaults must be labeled as assumptions, not market facts.
- A product is not compatible merely because it shares a protocol; register maps, control authority and firmware must be checked.

## Technology families

Initial generic archetypes:
- PV modules and inverters;
- wind turbines and controllers;
- AC/DC batteries and inverters;
- hot-water and high-temperature thermal storage;
- heat pumps with temperature-dependent capacity/COP maps;
- boilers and direct electric heaters;
- EV chargers and bidirectional chargers;
- PLCs, EMS controllers, meters and sensors.
