# Shared simulation model contract

**Contract schema version: 1.0.0**

This contract is the common numerical and temporal baseline for ESO component
models. It is intentionally independent of SAM, BREOS, EnergyPlus and other
reference engines. External engines may produce frozen reference fixtures;
they are not required at application runtime.

## Units and sign conventions

- Electrical energy: kwh_e; thermal energy: kwh_th.
- Electrical power: kw_e; thermal power: kw_th.
- Temperature: degrees Celsius for absolute temperature; kelvin for
  temperature differences where explicitly named.
- Energy values represent energy over an interval, not instantaneous power.
- Storage change is final stored energy minus initial stored energy; it may
  be positive or negative.
- Losses are non-negative energy leaving the modeled control volume.

## Time-series semantics

- Timestamps are UTC and identify interval starts.
- Intervals are half-open: [t_i, t_(i+1)).
- A flow value belongs to that interval and is expressed as interval energy.
- A state series has N+1 values for N intervals; the first is the initial state.
- Gaps, duplicate timestamps and mixed time zones must be rejected or explicitly
  normalized by an adapter. They must never be silently interpolated.

## Energy balance

Every model must expose a residual in kWh:

residual = input - output - storage_change - losses

For a correctly accounted control volume, the residual should be zero within
a documented numerical tolerance. The helper
eso.contracts.energy_balance_residual_kwh implements this definition.
Battery, lumped sand-store and single-node hot-water tank models report
per-step storage residuals and the maximum absolute residual over the run.
The integrated dispatcher additionally reports separate electrical-bus,
thermal-bus, battery, sand-store and water-store residuals per interval and
maximum absolute values for the run. The hot-water model caps standing loss at
the energy actually available, so a low-energy tank cannot lose more energy
than it contains.

Electrical-bus and thermal-network balances are separate control volumes.
They must not be mixed into one equation or hide conversion losses. The heat
pump reports estimated ambient heat uptake; electric and LPG boilers report
conversion losses. LPG fuel input is expressed as kWh_LHV, not litres.

## Result metadata and status

New serialized result formats must include:

- schema_version: this contract version;
- model_id and model_version;
- input_hash for reproducibility;
- UTC interval metadata and explicit units;
- per-step status: OK, CLAMPED or INFEASIBLE;
- per-step and whole-run balance diagnostics.

Existing Python simulation result dataclasses are transitional and do not yet
carry all of this metadata. This document does not claim that every current
model is already compliant.

## Validation requirements

- Reject non-finite values, invalid ranges, inconsistent series lengths and
  invalid time chronology.
- Test zero-input, zero-output, empty-series and boundary conditions.
- Compare component models against analytical cases before reference-engine
  comparisons.
- Reference fixtures must pin engine version, input hash, source data,
  units, timestamp convention and model configuration.
- Passing unit tests proves implementation behavior, not physical accuracy.
