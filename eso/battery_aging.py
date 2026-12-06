"""Transparent battery calendar/cycle ageing screening model.

All ageing coefficients are explicit inputs from a manufacturer source,
measured data or a clearly labelled screening assumption. No chemistry-wide
default degradation rates are supplied.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from collections.abc import Sequence


@dataclass(frozen=True)
class BatteryAgingSpec:
    nominal_capacity_kwh: float
    calendar_fade_fraction_per_year: float
    cycle_fade_fraction_per_efc: float
    reference_temperature_c: float
    temperature_factor_per_10c: float
    end_of_life_capacity_fraction: float = 0.80
    source_reference: str = ""
    data_quality: str = "ASSUMED_SCREENING"

    def validate(self) -> None:
        if not isfinite(self.nominal_capacity_kwh) or self.nominal_capacity_kwh <= 0:
            raise ValueError("nominal_capacity_kwh must be finite and > 0")
        for name in (
            "calendar_fade_fraction_per_year",
            "cycle_fade_fraction_per_efc",
        ):
            value = getattr(self, name)
            if not isfinite(value) or not 0 <= value < 1:
                raise ValueError(f"{name} must be finite and in [0, 1)")
        if not isfinite(self.reference_temperature_c):
            raise ValueError("reference_temperature_c must be finite")
        if (
            not isfinite(self.temperature_factor_per_10c)
            or self.temperature_factor_per_10c <= 0
        ):
            raise ValueError("temperature_factor_per_10c must be finite and > 0")
        if (
            not isfinite(self.end_of_life_capacity_fraction)
            or not 0 < self.end_of_life_capacity_fraction <= 1
        ):
            raise ValueError("end_of_life_capacity_fraction must be in (0, 1]")
        if self.data_quality not in {
            "MANUFACTURER_DATASHEET", "MEASURED", "LITERATURE_REFERENCE",
            "USER_INPUT", "ASSUMED_SCREENING",
        }:
            raise ValueError("Unsupported battery ageing data quality")
        if not self.source_reference.strip():
            raise ValueError("Battery ageing source_reference is required")


@dataclass(frozen=True)
class BatteryAgingYear:
    year: int
    capacity_start_kwh: float
    capacity_end_kwh: float
    state_of_health: float
    equivalent_full_cycles: float
    cycle_fade_fraction: float
    calendar_fade_fraction: float
    reached_end_of_life: bool


@dataclass(frozen=True)
class BatteryAgingSimulation:
    years: tuple[BatteryAgingYear, ...]
    final_capacity_kwh: float
    final_state_of_health: float
    end_of_life_year: int | None
    data_quality: str
    source_reference: str


def simulate_battery_aging(
    annual_discharge_energy_kwh_dc: Sequence[float],
    average_cell_temperature_c: Sequence[float],
    spec: BatteryAgingSpec,
) -> BatteryAgingSimulation:
    """Estimate annual capacity fade from EFC and average cell temperature.

    Discharge throughput is measured on the battery DC side. Cycle and
    calendar fade fractions are applied to the remaining capacity each year.
    The temperature multiplier is exponential per 10 K relative to the
    reference temperature and must be supplied from source data.
    """
    spec.validate()
    if len(annual_discharge_energy_kwh_dc) != len(average_cell_temperature_c):
        raise ValueError("Annual throughput and temperature series must match")
    capacity = spec.nominal_capacity_kwh
    rows = []
    end_of_life_year = None
    for index, (throughput, temperature) in enumerate(
        zip(annual_discharge_energy_kwh_dc, average_cell_temperature_c), start=1
    ):
        if not isfinite(throughput) or throughput < 0:
            raise ValueError(f"annual_discharge_energy_kwh_dc[{index - 1}] must be >= 0")
        if not isfinite(temperature):
            raise ValueError(f"average_cell_temperature_c[{index - 1}] must be finite")
        capacity_start = capacity
        efc = throughput / capacity_start if capacity_start > 0 else 0.0
        cycle_fade = min(1.0, efc * spec.cycle_fade_fraction_per_efc)
        temperature_multiplier = spec.temperature_factor_per_10c ** (
            (temperature - spec.reference_temperature_c) / 10.0
        )
        calendar_fade = min(
            1.0,
            spec.calendar_fade_fraction_per_year * temperature_multiplier,
        )
        total_fade = min(1.0, cycle_fade + calendar_fade)
        capacity = capacity_start * (1.0 - total_fade)
        soh = capacity / spec.nominal_capacity_kwh
        reached_eol = soh <= spec.end_of_life_capacity_fraction
        if reached_eol and end_of_life_year is None:
            end_of_life_year = index
        rows.append(BatteryAgingYear(
            year=index,
            capacity_start_kwh=capacity_start,
            capacity_end_kwh=capacity,
            state_of_health=soh,
            equivalent_full_cycles=efc,
            cycle_fade_fraction=cycle_fade,
            calendar_fade_fraction=calendar_fade,
            reached_end_of_life=reached_eol,
        ))
    return BatteryAgingSimulation(
        years=tuple(rows),
        final_capacity_kwh=capacity,
        final_state_of_health=capacity / spec.nominal_capacity_kwh,
        end_of_life_year=end_of_life_year,
        data_quality=spec.data_quality,
        source_reference=spec.source_reference,
    )
