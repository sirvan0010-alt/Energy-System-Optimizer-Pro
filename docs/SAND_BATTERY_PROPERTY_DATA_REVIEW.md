# Sand-battery material property data review

Date: 2026-12-05

## Executive finding

The current generic sand preset uses a constant specific heat capacity of
`0.84 kJ/(kg K)`. This is a screening assumption, not a verified
temperature-dependent property curve for pool-filter silica sand.

Primary technical sources reviewed show that silica/quartz heat capacity is
temperature dependent. The value 0.84 kJ/(kg K) should therefore not be treated
as a validated silica-sand property across the model's operating range. Do not
silently replace it with a single different constant: the next implementation
should support material-specific enthalpy curves with explicit provenance and
valid temperature ranges.

## Source 1 — NREL ENDURING silica type 460

Ma, Z. (2023), *Economic Long-Duration Electricity Storage by Using Low-Cost
Thermal Energy Storage and High-Efficiency Power Cycle (ENDURING)*,
NREL/TP-5700-84728, September 2023.
https://www.nrel.gov/docs/fy23osti/84728.pdf

The report describes a specific high-purity silica sand product, silica type
460, supplied by Covia. It reports:
- average particle diameter: 450 µm;
- real particle density: 2,650 kg/m³;
- bulk particle density: 1,543 kg/m³;
- bulk thermal conductivity: 1.402 W/(m K);
- SiO2: 99.65%;
- temperature-dependent specific heat based on NIST sources and actual DSC
  measurements using a Netzsch STA 449 F3 Jupiter;
- average specific heat above 1.1 kJ/(kg K) over 300–1,200 °C.

The report's heat-capacity curve includes the quartz alpha-beta inversion near
573 °C. These data are materially more relevant to granular thermal storage
than generic room-temperature handbook constants, but they describe the
specific type-460 material and high-temperature operating context. They are
not a certificate for ordinary pool-filter sand.

## Source 2 — H32 foundry silica sand

Xin Wang (2014), *Thermal physical and mechanical properties of raw sands and
sand cores for aluminum casting*, Montanuniversität Leoben thesis.
https://pure.unileoben.ac.at/ws/portalfiles/portal/1913494/AC12180044n01vt.pdf

Appendix Table A-16 presents an H32 silica-sand specific-heat curve. The
published graph is represented by approximate values, including about
1.24 kJ/(kg K) near ambient, 1.34 at 200 °C, 1.55 at 400 °C and 1.63 at
500 °C. The source also tabulates temperature-dependent bulk density for
foundry sand. The thesis uses these property tables in a foundry-core thermal
simulation workflow; it is not a packed-bed TES validation experiment, and
the plotted values are approximate graph readings in the available text
extraction. Treat this as a candidate comparative data set, not as the default
property curve for pool-filter quartz.

## Model implications

1. Keep the current constant-`cp` path available as a legacy/screening model,
   but label its material properties as assumed.
2. Add material-property datasets with metadata: material grade, supplier or
   source, measurement method, temperature range, units, uncertainty/quality
   grade, and whether values are measured, digitized from a graph, or assumed.
3. Do not mix grain density, packed bulk density and void fraction. Geometry
   should derive from a consistent pair of particle density and void fraction;
   an externally supplied bulk density must be a separate packing/measurement
   input, not applied a second time.
4. Implement temperature-dependent storage using specific enthalpy
   (h(T)=\int c_p(T)\,dT\), not by multiplying a single instantaneous
   (c_p(T)\) by a temperature difference. Each solid node's stored energy,
   exchange update and energy-balance residual must use the same enthalpy
   function. Temperature recovery from enthalpy needs a bounded monotonic
   inversion.
5. Never extrapolate a property curve beyond its documented range without an
   explicit, visible policy. A missing range must produce a warning or an
   unsupported-model status.
6. Treat the alpha-beta quartz transition separately. A smooth interpolation
   through the transition region would erase the heat-capacity peak and phase
   enthalpy effect. Do not enable a high-temperature quartz curve without
   appropriate material and cycling evidence.
7. Validate every selected curve against independent values and test
   enthalpy integration, monotonic inversion, constant-cp backward
   compatibility, energy closure and behavior at both ends of the supported
   temperature range.

## Implementation status and remaining sequence

The first foundation step is now implemented in `eso/sand_properties.py`
(PR #7): a traceable cp(T) dataset schema, source-quality classification,
bounded linear interpolation, piecewise-linear enthalpy integration and
bounded enthalpy-to-temperature inversion. Unit tests cover the mathematical
behavior. The existing packed-bed solver is deliberately unchanged and still
uses the legacy constant-cp screening assumption.

Remaining steps:

- Add an optional H32 illustrative curve marked `GRAPH_DIGITIZED_APPROXIMATE`
  only when its graph readings and limitations are visible to the user.
- Add a separate NREL silica type-460 dataset only after the actual Figure 4
  values have been digitized and independently reviewed; record the exact
  NREL material grade and the 300–1,200 °C range.
- Integrate enthalpy-based solid-node storage behind an opt-in model mode.
  The energy update, wall losses, stored-energy calculation and residual must
  all use the same enthalpy function. Keep constant-cp mode for regression.
- Validate the new solver mode against analytical limits and independent
  reference data before considering annual simulation or dispatch.

## Explicit non-claims

Neither source proves that every commercially sold pool-filter sand has the
same heat capacity, purity, expansion, grain shape, packing behavior or
thermal-cycle life. Neither source validates this repository's current
packed-bed solver. Material-specific lab characterization remains necessary
for a real design.
