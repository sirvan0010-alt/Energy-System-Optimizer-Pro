# Architecture decision records

## ADR-001: User-configurable technology scope

**Decision:** Each project stores an independent state for each technology family: Auto, Include or Exclude.

**Reason:** Different homes have different resources, existing equipment, budgets, preferences and regulatory constraints. The software must not impose one standard bundle.

## ADR-002: Vendor-neutral core

**Decision:** Keep physical technology models independent from manufacturer catalogs and automation platforms.

**Reason:** A user should be able to compare generic system architectures before choosing products. Manufacturer-specific data is an optional layer.

## ADR-003: Supervisory automation only

**Decision:** The optimizer may propose schedules, setpoints and interface documentation but must not be the sole safety controller.

**Reason:** Electrical, thermal, pressure, battery and grid protection must remain local and independently safe.

## ADR-004: Transparent screening before complex optimization

**Decision:** Start with simple, inspectable calculations and label their limitations. Add chronological simulation and mathematical optimization only when test cases and data quality support them.

**Reason:** An explainable limited model is safer and more useful than an opaque model that overstates accuracy.
