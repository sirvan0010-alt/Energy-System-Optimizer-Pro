# Storage and integrated simulation models

## Battery chemistry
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

## Hydrogen
Chronological LHV dispatch includes electrolyzer/fuel-cell power limits, tank
capacity, compression electricity and a simplified leakage fraction. It does not
design pressure vessels or compressors and excludes purity, water treatment,
auxiliary loads, start-up/ramp limits, ventilation, hazardous-area classification
and safety certification.

## Integrated dispatch and optimization
The integrated engine couples PV, electric load, battery, optional hydrogen,
sand heat storage, heat demand and grid. The first dispatch policy is deterministic.
The sizing search ranks finite candidate combinations by illustrative CAPEX plus
unserved-load penalties; it is not a global optimizer or lifecycle financial model.
Tariffs, export revenue, replacement cashflows, discounting, degradation and
multi-year weather uncertainty remain future work.

Electrical energy/power use kWh/kW; useful thermal energy/power use kWh_th/kW_th;
hydrogen mass is kg and chemical energy is LHV-based. Do not treat kWh_th and
kWh_e as interchangeable. Outputs are preliminary screening results, not
certified equipment or safety designs.
