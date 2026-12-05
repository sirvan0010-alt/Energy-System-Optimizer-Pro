# Automation planner: scope and design rules

## User choice

Automation is optional and selected independently for each project:

- Recommend a platform;
- Loxone;
- Siemens LOGO! / S7 or other Siemens PLC;
- Home Assistant;
- generic PLC / industrial EMS;
- custom integration;
- no central automation.

The selected platform must not change the physical energy-system sizing unless a real interface or control constraint makes a device incompatible.

## Planned outputs

- architecture diagram and responsibility boundaries;
- device and protocol compatibility matrix;
- Modbus TCP/RTU register map references where officially available;
- MQTT topic/interface proposal;
- digital and analog I/O list;
- control points, units, read/write direction and update rate;
- operating modes: self-consumption, low tariff, backup reserve, comfort, safe fallback;
- alarms, interlocks and loss-of-communications behavior.

## Platform notes

### Loxone
Potentially suitable for residential building automation and supervisory energy management. Confirm exact Miniserver extensions, supported device integrations, Modbus capability and licensing for the selected installation.

### Siemens LOGO! / S7
LOGO! is suitable for compact sequential logic, pump/valve control and simple interlocks. More complex multi-energy optimization, data handling and extensive communications may require an S7 PLC or separate EMS. Confirm exact LOGO! generation and communication module before generating a design.

### Home Assistant
Useful as an integration, visualization and orchestration layer. Do not treat it as a substitute for certified protective controls or a deterministic safety PLC.

### Generic PLC / EMS
Use protocol-neutral point lists and explicit ownership of each control loop. Avoid two controllers writing the same setpoint without arbitration.

## Safety boundary

Grid protection, anti-islanding, battery BMS protections, thermal cut-outs, pressure/flow protection, burner safety and emergency stops must remain local, certified and independent of cloud services or the optimizer. The planner provides engineering documentation, not deployable safety code.


## Energy Management System (HEMS/BEMS)

The planner covers whole-building energy efficiency and energy-cost optimization, not merely tariff-based switching. The user can choose one platform, a hybrid architecture or no central automation:

- Loxone — integrated residential building automation and energy management.
- Siemens LOGO! — compact PLC; Siemens S7 where I/O count, communication or control complexity requires it.
- Home Assistant — open-source supervisory integration and orchestration layer.
- Other PLC/EMS/BMS — Modbus TCP/RTU, MQTT, BACnet/IP, OPC UA or documented local/vendor APIs where the selected equipment actually supports them.
- No automation — manual/standalone control, with the optimizer still providing schedules and recommendations.

Exact device model, interface, register/entity map, firmware and write permissions must be verified. Do not assume universal protocol compatibility.

## Czech NT/VT and supplier-price model

These are separate inputs and must never be conflated.

### Low/high distribution tariff (NT/VT)

- Store the property's actual distribution tariff, distributor, HDO receiver/code or other verified state source, and validity dates.
- Prefer the real HDO/meter contact or an authoritative distributor source for current tariff state.
- A manually entered timetable is only a fallback and must be marked estimated.
- Do not hard-code universal night hours: switching times depend on the connection point and can change.
- Calculate the actual bill components. NT distribution does not automatically mean every supplier commodity component is also cheaper.

### Supplier commodity prices

Support fixed prices, separate VT/NT commodity prices, time-of-use schedules, dynamic hourly/quarter-hourly prices when available from a supported provider, export remuneration (including negative prices where applicable), VAT, regulated charges, monthly fees and export fees.

Every tariff record must declare currency, units, VAT treatment, valid interval, source and timestamp. The optimizer must calculate the complete marginal cost/benefit of import and export at each interval, not compare only headline prices.

## Controllable devices and building functions

Coordinate PV/wind/micro-hydro, grid import/export, battery SOC and reserve, hot-water/buffer tanks, heat pumps, boilers, EV charging and departure SOC, flexible household loads, ventilation/heat recovery, cooling, shading, room temperature zones, occupancy, pumps, peak demand, main-breaker limits, backup and critical circuits.

Where supported, also plan weather-compensated heating curves, zone heating/cooling, blinds based on sun and overheating, ventilation by occupancy/air quality, DHW schedules, circulation, lighting, standby reduction and energy/water submetering.

For each flexible load define priority, allowed time window, required completion energy, minimum run/off time, comfort bounds, user override and load-shedding class.

## Example strategy (user-configurable)

1. Maintain safety, minimum comfort, DHW hygiene and critical services.
2. Respect equipment limits, grid import cap and battery reserve.
3. Use renewable surplus for suitable flexible loads.
4. Schedule deferrable loads in genuinely low total-cost intervals using both NT/VT state and commodity price.
5. Operate the battery only when avoided cost or resilience value justifies conversion losses, degradation and network charges.
6. Preheat/precool the building and thermal stores only within comfort and equipment limits.
7. Prefer local use over export only when economically and technically beneficial.
8. During outages, follow critical-load priorities and the declared islanding strategy.

Provide comfort-first, cost-first, self-consumption-first, reserve-first, low-carbon, peak-limit and off-grid resilience modes. Generate day-ahead schedules and re-optimize intraday as measurements, HDO state and forecasts change. If Internet/cloud/optimizer fails, revert to deterministic local schedules. Manual override is always available.

## Interfaces and implementation safety

Preferred integration order: documented local protocols (Modbus TCP/RTU, MQTT, BACnet/IP, OPC UA or local API), documented hardwired I/O or meter contacts, explicitly enabled cloud APIs only when local control is unavailable, then manual schedules.

Each point records device identity, protocol, endpoint, firmware, register/entity, data type, units, scaling, sign, valid range, read/write access, update rate, stale-data timeout, control authority, interlocks and fallback value.

Implement read-only monitoring first. No two controllers may write the same setpoint without explicit arbitration. Protective functions remain local and independent: fire/CO/gas safety, burner protections, thermal cut-outs, pressure/flow protection, BMS, anti-islanding and emergency stops must not depend on cloud or optimizer availability.

## Planner outputs

For each candidate produce controller/modules list, estimated I/O and spare capacity, topology and communication diagram, meter/sensor/actuator list, point/register/entity schedule, control sequences/state diagrams, tariff and energy strategy, peak/load-shedding strategy, network segmentation recommendations, failure/fallback matrix, estimated hardware/wiring/commissioning/lifecycle costs, complexity and vendor-lock-in assessment. Export vendor-neutral documentation before any vendor-specific implementation.

## Validation

Test HDO/NT/VT transitions, daylight-saving changes, stale/missing tariff data, tariff contract changes, VAT/units, negative prices, missing price intervals, simultaneous EV/heat-pump/heater loads, peak limits, battery degradation/reserve, comfort/DHW limits, forecast errors, controller restart, communications loss, manual override and safe fallback.

Compare simulated savings with measured bills and operation before making savings claims. This planner is supervisory design/optimization, not a generator of unreviewed safety-critical PLC logic or automatic live deployment.
