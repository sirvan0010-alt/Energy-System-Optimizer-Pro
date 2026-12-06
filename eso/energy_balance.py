"""Independent first-law energy ledger for sand-battery architectures.

All energies are interval totals in kWh. Thermal and electrical quantities are
kept as separate input categories, then combined only at the system boundary.
This ledger does not infer missing upstream energy for an external heat source.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class EnergyBalanceLedger:
    heater_electricity_kwh_e: float = 0.0
    auxiliary_electricity_kwh_e: float = 0.0
    external_thermal_input_kwh_th: float = 0.0
    stored_energy_change_kwh_th: float = 0.0
    useful_heat_delivered_kwh_th: float = 0.0
    wall_and_standing_losses_kwh_th: float = 0.0
    heater_conversion_losses_kwh_th: float = 0.0
    exhaust_or_vapor_enthalpy_kwh_th: float = 0.0
    auxiliary_energy_dissipation_kwh: float = 0.0
    other_measured_energy_out_kwh: float = 0.0

    def validate(self) -> None:
        for name, value in self.__dict__.items():
            if not isfinite(value):
                raise ValueError(f"{name} must be finite")
            if name != "stored_energy_change_kwh_th" and value < 0:
                raise ValueError(f"{name} must be >= 0")

    @property
    def total_energy_input_kwh(self) -> float:
        self.validate()
        return (
            self.heater_electricity_kwh_e
            + self.auxiliary_electricity_kwh_e
            + self.external_thermal_input_kwh_th
        )

    @property
    def total_energy_accounted_kwh(self) -> float:
        self.validate()
        return (
            self.stored_energy_change_kwh_th
            + self.useful_heat_delivered_kwh_th
            + self.wall_and_standing_losses_kwh_th
            + self.heater_conversion_losses_kwh_th
            + self.exhaust_or_vapor_enthalpy_kwh_th
            + self.auxiliary_energy_dissipation_kwh
            + self.other_measured_energy_out_kwh
        )

    @property
    def residual_kwh(self) -> float:
        return self.total_energy_input_kwh - self.total_energy_accounted_kwh

    @property
    def closure_fraction(self) -> float | None:
        total = self.total_energy_input_kwh
        if total == 0:
            return None
        return 1.0 - abs(self.residual_kwh) / total

    def assert_closed(self, tolerance_kwh: float = 1e-6) -> None:
        if not isfinite(tolerance_kwh) or tolerance_kwh < 0:
            raise ValueError("tolerance_kwh must be finite and >= 0")
        if abs(self.residual_kwh) > tolerance_kwh:
            raise ValueError(
                f"Energy balance does not close: residual={self.residual_kwh:.9g} kWh"
            )
