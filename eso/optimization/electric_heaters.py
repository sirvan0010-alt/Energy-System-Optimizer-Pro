"""Electric resistance-heater contracts for stratified thermal storage.

Electrical power is represented on its native bus (AC or dedicated PV DC).
Thermal output is injected into the explicitly selected tank node.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class ElectricHeaterSpec:
    """One independently controlled resistance heater.

    supply_type is AC_GRID (AC electricity bus; PV/grid mix is optimized)
    or DC_PV (dedicated PV DC bus, never the AC inverter output).
    Power is kW_e; efficiency is an explicit dimensionless input.
    """

    name: str
    supply_type: str
    node_index: int
    rated_power_kw: float
    efficiency: float
    availability_fraction: Sequence[float] | None = None

    def validate(self, n: int, node_count: int) -> dict[str, object]:
        if not self.name or not self.name.strip():
            raise ValueError("electric heater name must not be empty")
        if self.supply_type not in {"AC_GRID", "DC_PV"}:
            raise ValueError("electric heater supply_type must be AC_GRID or DC_PV")
        if isinstance(self.node_index, bool) or not isinstance(self.node_index, int):
            raise ValueError("electric heater node_index must be an integer")
        if not 0 <= self.node_index < node_count:
            raise ValueError("electric heater node_index is outside the tank")
        if not isfinite(self.rated_power_kw) or self.rated_power_kw <= 0:
            raise ValueError("electric heater rated_power_kw must be finite and > 0")
        if not isfinite(self.efficiency) or not 0 < self.efficiency <= 1:
            raise ValueError("electric heater efficiency must be explicitly in (0, 1]")
        if self.availability_fraction is None:
            availability = None
        else:
            import numpy as np

            availability = np.asarray(self.availability_fraction, dtype=float)
            if availability.shape != (n,) or not np.isfinite(availability).all():
                raise ValueError(
                    f"electric heater {self.name!r} availability_fraction must contain {n} finite hourly values"
                )
            if np.any((availability < 0) | (availability > 1)):
                raise ValueError("electric heater availability_fraction must be in [0, 1]")
        return {"availability_fraction": availability}


def validate_heater_bank(
    heaters: Sequence[ElectricHeaterSpec], n: int, node_count: int
) -> list[dict[str, object]]:
    """Validate a bank and reject ambiguous duplicate names."""
    if not heaters:
        return []
    names = [heater.name.strip() for heater in heaters]
    if len(set(names)) != len(names):
        raise ValueError("electric heater names must be unique")
    return [heater.validate(n, node_count) for heater in heaters]
