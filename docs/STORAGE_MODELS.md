# Storage simulation core

This module introduces technology-specific storage models with explicit energy
domains and units:

- Electrical batteries (LFP, NMC, Li-polymer or other chemistries) use a common
  SOC/efficiency/power model. Chemistry is metadata; use measured or
  manufacturer-specified parameters for each product.
- Sand stores model sensible thermal energy, sand mass, specific heat,
  usable temperature swing, charge/discharge thermal power and standing losses.
- Hydrogen models the LHV-based electrolyzer/fuel-cell chain and calculates
  storage mass required for a target electrical delivery.

## Unit conventions

- Electrical energy: kWh_e; electrical power: kW_e.
- Thermal energy: kWh_th; thermal power: kW_th.
- Hydrogen mass: kg; hydrogen energy basis: lower heating value (LHV).

## Important model boundaries

The sand model is a lumped thermal-mass approximation. It does not yet resolve
temperature gradients, geometry, insulation layers, heat exchanger limits,
temperature-dependent material properties or conversion of stored heat back
to electricity. The hydrogen model currently provides sizing and round-trip
efficiency accounting, not pressure-vessel design, compressor dynamics,
leakage, purity, water consumption, start-up or degradation. Battery dispatch
does not yet model inverter losses, temperature, C-rate ageing or calendar
degradation. These are explicit future extensions, not silently assumed away.

The models are deterministic and intended for engineering screening and
chronological simulation development, not certified equipment selection.
