# Storage and integrated simulation models

## Electrical batteries
LFP, NMC and Li-polymer screening presets are provided. They are illustrative only.
Li-polymer describes cell construction and does not uniquely identify cathode
chemistry. Replace values with manufacturer data for usable SOC, AC efficiency,
power, temperature, ageing and warranty conditions.

## Sand thermal storage
The model calculates sensible heat (mass times specific heat times temperature
swing), cylindrical sand volume and diameter for a selected height, surface area
and first-order standing loss (U*A*temperature difference). It does not resolve
temperature gradients, void fraction, thermal bridges, refractory design, heat
exchanger pinch points or vessel engineering. Vessel size must include insulation,
freeboard and shell beyond the sand volume.

## Hot-water thermal storage
The water-tank model sizes water mass and volume from required useful heat and
temperature swing using water density and specific heat. It supports a single-node
temperature state, heater input power, heat-exchanger output power and first-order
standing losses. In the integrated dispatch model, the tank is represented by
usable thermal capacity, charge/discharge power and a daily fractional heat loss.
The detailed tank model is a separate API and exposes temperature per timestep.

The current models do not resolve stratification, mixing, pipe losses, recirculation,
coil approach temperatures, flow rates, pressure, expansion vessel sizing, water
quality, Legionella control strategy or scald protection. Real installations need
manufacturer data and qualified hydraulic/safety design. Electrical heater input
(kWh_e) and stored useful heat (kWh_th) are reported separately.

## Integrated dispatch and optimization
The integrated engine couples PV, electric load, battery, optional sand and hot-water
thermal stores, heat demand and grid. The first dispatch policy is deterministic.
The sizing search ranks finite candidate combinations by illustrative CAPEX plus
unserved-load penalties; it is not a global optimizer or lifecycle financial model.
Tariffs, export revenue, replacement cashflows, discounting, degradation and
multi-year weather uncertainty remain future work.

Electrical energy/power use kWh/kW; useful thermal energy/power use kWh_th/kW_th.
Do not treat kWh_th and kWh_e as interchangeable. Outputs are preliminary screening
results, not certified equipment or safety designs.
