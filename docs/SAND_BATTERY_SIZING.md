# Preliminary sand-battery sizing

## Purpose

The eso.sand_sizing module provides a first-pass calculation from a requested
useful thermal capacity, solid-temperature swing, bed height and discharge
power. It is a transparent screening tool, not a construction design or
equipment selection certificate.

## Inputs

- Requested useful thermal capacity [kWh_th].
- Usable solid-temperature swing [K].
- Packed-bed height [m].
- Target thermal discharge power [kW_th].
- Assumed air temperature drop across the bed [K].
- Material preset, void fraction and utilization factor.
- Fan and heater efficiencies; optional maximum acceptable bed pressure drop.

All assumptions are explicit. The utilization factor is a user-selected
derating factor, not a measured property or a result of the transient model.

## Equations

For constant specific heat:

m_s = E_useful * 3600 / (cp_s * deltaT_s * f_use)

where capacity is kWh, specific heat is kJ/(kg K), temperature swing is K,
and f_use is the utilization factor.

Packed volume and cylindrical cross-section:

V_b = m_s / [rho_s * (1 - epsilon)]

A_b = V_b / H_b

D_b = sqrt(4 * A_b / pi)

Air mass flow at the requested thermal power:

m_dot_a = P_th * 1000 / (cp_a * deltaT_a)

The module then estimates bed pressure drop with the Ergun equation and ideal
fan power from P_fan = delta_p * V_dot / eta_f. The heater electrical input
is only P_th / eta_h; this is not a heater-element design.

## Output

The result includes sand mass, ideal and derated usable capacity, packed
volume, bed height, equivalent internal diameter, air mass/volume flow,
ideal bed pressure drop, ideal fan power, heater input and the complete
SandBedSpec to use as the initial state for a transient simulation.

## Important limits

- Constant heat capacity is assumed over the full temperature swing.
- No temperature-dependent properties, axial/radial gradients, heat-exchanger
  pinch, thermocline outlet threshold or dynamic discharge profile are solved
  by this sizing function.
- The utilization factor is not automatically inferred from the packed-bed
  simulation.
- Fan power excludes external ducts, filters, manifolds, heater, heat
  exchanger, bends and fittings.
- Heater input does not size elements, electrical wiring, switching,
  overcurrent protection or controls.
- Vessel wall thickness, thermal expansion, insulation build-up, supports,
  pressure relief, fire safety and building/fire-code compliance are outside
  scope.
- The result is a starting point for scenario simulation and engineering
  review, not a construction-ready design.

## Next engineering gate

Run the returned screening_spec through the transient model with a defined
charge/discharge profile. Compare delivered heat above the required supply
temperature, not only ideal stored kWh. Then validate with measured
temperature-position-time data from a representative test rig before using
the detailed model in whole-house dispatch.
