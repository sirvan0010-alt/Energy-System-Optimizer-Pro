# Modular sand thermal plant — screening model

## Implemented contract

The module eso/thermal_plant.py introduces a vendor-neutral aggregate plant model:

- multiple independently sized and initialized thermal modules;
- per-module usable thermal capacity, temperature limits, charge/discharge power, efficiencies and standing-loss fraction;
- sequential module dispatch in declared order;
- one shared secondary-side heat exchanger with UA, maximum duty, minimum approach, secondary flow, supply-temperature limit and pump/fan parasitics;
- interval energy-balance residual and explicit electrical auxiliary consumption.

The input source_surplus_kw_th is surplus after direct heat demand has already been served. This boundary prevents the same source heat from being counted both as direct delivery and storage charging. The model chooses charging when there is no heat demand and discharging when demand is present; it does not charge and discharge simultaneously.

## Model limitations

This is an hourly/lumped dispatch model. Module temperature is mapped linearly to usable stored energy, so this module is not a substitute for the detailed temperature-dependent packed-bed solver. The heat-exchanger transfer limit uses a transparent UA-times-driving-temperature screening bound and secondary-side flow/supply constraints; it is not an LMTD or manufacturer performance-map calculation. Primary-side fluid hydraulics, bypass/control-valve behavior, stratified secondary buffer tanks and dynamic exchanger thermal mass are not represented.

No SANDTHERM or other vendor performance values are hard-coded. All module and exchanger ratings are explicit scenario inputs. The result is not certified equipment sizing or physical validation.
