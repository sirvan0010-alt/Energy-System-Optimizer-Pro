"""Temperature-aware electrical battery operation and empirical ageing.

This module is a parameterized engineering model, not a chemistry-independent
cell model. Ageing coefficients and temperature/power curves must come from a
specific product datasheet or measured characterization. No chemistry preset
is silently substituted for missing product data.

Energy boundary: charge/discharge requests and reported conversion losses are
at the AC terminals. Battery stored energy is the internal DC-side state.
"""
from __future__ import annotations

from collections.abc import Sequence
from itertools import pairwise
from dataclasses import dataclass
from math import exp, isfinite

from .storage import BatterySpec

_GAS_CONSTANT_J_MOL_K = 8.314462618


def _finite_positive(name: str, value: float, *, allow_zero: bool = False) -> None:
    if not isfinite(value) or (value < 0 if allow_zero else value <= 0):
        operator = ">= 0" if allow_zero else "> 0"
        raise ValueError(f"{name} must be finite and {operator}")


@dataclass(frozen=True)
class BatteryPowerDeratingCurve:
    """User-supplied fraction of rated AC power versus battery temperature."""

    points_c_fraction: tuple[tuple[float, float], ...]

    def validate(self) -> None:
        if len(self.points_c_fraction) < 2:
            raise ValueError("Power derating curve requires at least two points")
        previous_temperature = float("-inf")
        for temperature, fraction in self.points_c_fraction:
            if not isfinite(temperature) or temperature <= previous_temperature:
                raise ValueError("Curve temperatures must be finite and strictly increasing")
            if not isfinite(fraction) or not 0 <= fraction <= 1:
                raise ValueError("Power fractions must be finite and in [0, 1]")
            previous_temperature = temperature

    def fraction_at(self, temperature_c: float) -> float | None:
        """Return linear interpolation; None means outside the measured curve."""
        self.validate()
        if not isfinite(temperature_c):
            raise ValueError("temperature_c must be finite")
        points = self.points_c_fraction
        if temperature_c < points[0][0] or temperature_c > points[-1][0]:
            return None
        for (t0, f0), (t1, f1) in pairwise(points):
            if t0 <= temperature_c <= t1:
                ratio = (temperature_c - t0) / (t1 - t0)
                return f0 + ratio * (f1 - f0)
        return points[-1][1]


@dataclass(frozen=True)
class BatteryThermalSpec:
    """Lumped battery thermal parameters; all values are product/test inputs."""

    thermal_capacity_kwh_per_k: float
    thermal_conductance_kw_per_k: float
    heat_fraction_of_conversion_loss: float
    minimum_operating_temperature_c: float
    maximum_operating_temperature_c: float

    def validate(self) -> None:
        _finite_positive("thermal_capacity_kwh_per_k", self.thermal_capacity_kwh_per_k)
        _finite_positive(
            "thermal_conductance_kw_per_k",
            self.thermal_conductance_kw_per_k,
            allow_zero=True,
        )
        if (
            not isfinite(self.heat_fraction_of_conversion_loss)
            or not 0 <= self.heat_fraction_of_conversion_loss <= 1
        ):
            raise ValueError("heat_fraction_of_conversion_loss must be in [0, 1]")
        if (
            not isfinite(self.minimum_operating_temperature_c)
            or not isfinite(self.maximum_operating_temperature_c)
            or self.minimum_operating_temperature_c >= self.maximum_operating_temperature_c
        ):
            raise ValueError("Invalid battery operating temperature limits")


@dataclass(frozen=True)
class BatteryAgeingSpec:
    """Empirical fade coefficients at stated reference conditions.

    cycle_fade_fraction_per_efc is fractional capacity loss per equivalent
    full cycle at reference C-rate. calendar_fade_fraction_per_day_ref is the
    fractional capacity loss per day at reference_temperature_c. Activation
    energy applies an Arrhenius temperature multiplier to calendar ageing.
    """

    cycle_fade_fraction_per_efc: float
    calendar_fade_fraction_per_day_ref: float
    reference_temperature_c: float
    activation_energy_j_mol: float
    reference_c_rate: float
    cycle_rate_exponent: float
    minimum_capacity_fraction: float

    def validate(self) -> None:
        for name in (
            "cycle_fade_fraction_per_efc",
            "calendar_fade_fraction_per_day_ref",
            "activation_energy_j_mol",
            "cycle_rate_exponent",
        ):
            _finite_positive(name, getattr(self, name), allow_zero=True)
        if self.cycle_fade_fraction_per_efc >= 1:
            raise ValueError("cycle_fade_fraction_per_efc must be < 1")
        if self.calendar_fade_fraction_per_day_ref >= 1:
            raise ValueError("calendar_fade_fraction_per_day_ref must be < 1")
        _finite_positive("reference_c_rate", self.reference_c_rate)
        _finite_positive("minimum_capacity_fraction", self.minimum_capacity_fraction)
        if self.minimum_capacity_fraction > 1:
            raise ValueError("minimum_capacity_fraction must be <= 1")
        if not isfinite(self.reference_temperature_c) or self.reference_temperature_c <= -273.15:
            raise ValueError("reference_temperature_c must be above absolute zero")


@dataclass(frozen=True)
class BatteryLifecycleStep:
    charge_ac_kwh: float
    discharge_ac_kwh: float
    stored_energy_kwh: float
    available_capacity_kwh: float
    soc: float
    temperature_c: float
    power_derating_fraction: float
    conversion_loss_kwh: float
    external_conversion_loss_kwh: float
    battery_heat_generated_kwh: float
    heat_to_ambient_kwh: float
    capacity_fade_kwh: float
    aging_energy_unavailable_kwh: float
    equivalent_full_cycles_increment: float
    energy_balance_residual_kwh: float
    thermal_balance_residual_kwh: float
    status: str


@dataclass(frozen=True)
class BatteryLifecycleSimulation:
    steps: tuple[BatteryLifecycleStep, ...]
    final_soc: float
    final_temperature_c: float
    final_available_capacity_kwh: float
    total_charge_ac_kwh: float
    total_discharge_ac_kwh: float
    total_conversion_loss_kwh: float
    total_external_conversion_loss_kwh: float
    total_battery_heat_generated_kwh: float
    total_heat_to_ambient_kwh: float
    total_capacity_fade_kwh: float
    total_aging_energy_unavailable_kwh: float
    equivalent_full_cycles: float
    max_abs_energy_balance_residual_kwh: float
    max_abs_thermal_balance_residual_kwh: float


def _arrhenius_factor(
    temperature_c: float,
    reference_temperature_c: float,
    activation_energy_j_mol: float,
) -> float:
    temperature_k = temperature_c + 273.15
    reference_k = reference_temperature_c + 273.15
    return exp(
        -activation_energy_j_mol
        / _GAS_CONSTANT_J_MOL_K
        * (1.0 / temperature_k - 1.0 / reference_k)
    )


def simulate_battery_lifecycle(
    charge_request_ac_kwh: Sequence[float],
    discharge_request_ac_kwh: Sequence[float],
    ambient_temperature_c: Sequence[float],
    battery: BatterySpec,
    thermal: BatteryThermalSpec,
    ageing: BatteryAgeingSpec,
    power_curve: BatteryPowerDeratingCurve,
    *,
    initial_temperature_c: float,
    timestep_hours: float = 1.0,
) -> BatteryLifecycleSimulation:
    """Chronological AC-side dispatch with temperature and empirical capacity fade.

    The caller supplies requested AC-terminal charge/discharge energies per
    interval. Simultaneous charge and discharge is rejected. Temperature
    derating is interpolated only inside the supplied curve; outside it, power
    is zero rather than extrapolated. Operating-temperature limits are hard
    software limits, not a substitute for the BMS.

    Capacity fade is applied after each interval. Stored energy is scaled by
    the remaining-capacity ratio so SOC is preserved; the corresponding
    unavailable energy is explicitly included in the energy balance.
    """
    battery.validate()
    thermal.validate()
    ageing.validate()
    power_curve.validate()
    _finite_positive("timestep_hours", timestep_hours)
    if not isfinite(initial_temperature_c) or initial_temperature_c <= -273.15:
        raise ValueError("initial_temperature_c must be above absolute zero")
    n = len(charge_request_ac_kwh)
    if len(discharge_request_ac_kwh) != n or len(ambient_temperature_c) != n:
        raise ValueError("All battery request and ambient-temperature series must match")

    nominal_capacity = battery.capacity_kwh
    available_capacity = nominal_capacity
    stored = nominal_capacity * battery.initial_soc
    temperature = initial_temperature_c
    rows: list[BatteryLifecycleStep] = []

    for index, (charge_request, discharge_request, ambient) in enumerate(
        zip(charge_request_ac_kwh, discharge_request_ac_kwh, ambient_temperature_c)
    ):
        values = (float(charge_request), float(discharge_request), float(ambient))
        if not all(isfinite(value) for value in values):
            raise ValueError(f"Non-finite battery input at timestep {index}")
        charge_request, discharge_request, ambient = values
        if charge_request < 0 or discharge_request < 0:
            raise ValueError(f"Battery energy requests must be >= 0 at timestep {index}")
        if charge_request > 0 and discharge_request > 0:
            raise ValueError("Simultaneous battery charge and discharge is not supported")
        if ambient <= -273.15:
            raise ValueError(f"Ambient temperature below absolute zero at timestep {index}")

        stored_before = stored
        temperature_before = temperature
        capacity_before = available_capacity
        curve_fraction = power_curve.fraction_at(temperature)
        within_operating_range = (
            thermal.minimum_operating_temperature_c
            <= temperature
            <= thermal.maximum_operating_temperature_c
        )
        at_end_of_life = (
            available_capacity
            <= nominal_capacity * ageing.minimum_capacity_fraction + 1e-12
        )
        if at_end_of_life:
            derating = 0.0
            status = "END_OF_LIFE"
        elif not within_operating_range:
            derating = 0.0
            status = "TEMPERATURE_LIMIT"
        elif curve_fraction is None:
            derating = 0.0
            status = "OUTSIDE_DERATING_CURVE"
        else:
            derating = curve_fraction
            status = "OK"

        charge = 0.0
        discharge = 0.0
        charge_dc = 0.0
        discharge_dc = 0.0
        if charge_request > 0 and derating > 0:
            charge = min(
                charge_request,
                battery.max_charge_kw * derating * timestep_hours,
                max(0.0, available_capacity * battery.max_soc - stored)
                / battery.charge_efficiency,
            )
            charge_dc = charge * battery.charge_efficiency
            stored += charge_dc
        elif discharge_request > 0 and derating > 0:
            discharge = min(
                discharge_request,
                battery.max_discharge_kw * derating * timestep_hours,
                max(0.0, stored - available_capacity * battery.min_soc)
                * battery.discharge_efficiency,
            )
            discharge_dc = discharge / battery.discharge_efficiency
            stored -= discharge_dc

        charge_loss = charge - charge_dc
        discharge_loss = discharge_dc - discharge
        conversion_loss = charge_loss + discharge_loss
        battery_heat = conversion_loss * thermal.heat_fraction_of_conversion_loss
        external_loss = conversion_loss - battery_heat

        # Exact solution of a lumped first-order thermal model for constant
        # ambient temperature and average heat generation over this interval.
        heat_power_kw = battery_heat / timestep_hours
        thermal_capacity = thermal.thermal_capacity_kwh_per_k
        conductance = thermal.thermal_conductance_kw_per_k
        if conductance == 0:
            temperature = temperature + battery_heat / thermal_capacity
            heat_to_ambient = 0.0
        else:
            equilibrium_temperature = ambient + heat_power_kw / conductance
            decay = exp(-conductance * timestep_hours / thermal_capacity)
            temperature = equilibrium_temperature + (
                temperature - equilibrium_temperature
            ) * decay
            heat_to_ambient = battery_heat - thermal_capacity * (
                temperature - temperature_before
            )

        throughput_dc = charge_dc + discharge_dc
        efc = throughput_dc / (2.0 * nominal_capacity)
        average_power_kw = max(charge_dc, discharge_dc) / timestep_hours
        c_rate = average_power_kw / nominal_capacity if nominal_capacity else 0.0
        rate_multiplier = (
            c_rate / ageing.reference_c_rate
        ) ** ageing.cycle_rate_exponent if c_rate > 0 else 0.0
        cycle_fade = capacity_before * ageing.cycle_fade_fraction_per_efc * efc * rate_multiplier
        calendar_multiplier = _arrhenius_factor(
            temperature_before,
            ageing.reference_temperature_c,
            ageing.activation_energy_j_mol,
        )
        calendar_fade = (
            capacity_before
            * ageing.calendar_fade_fraction_per_day_ref
            * (timestep_hours / 24.0)
            * calendar_multiplier
        )
        maximum_fade = max(
            0.0,
            capacity_before - nominal_capacity * ageing.minimum_capacity_fraction,
        )
        capacity_fade = min(cycle_fade + calendar_fade, maximum_fade)
        aging_energy_unavailable = (
            stored * capacity_fade / capacity_before if capacity_before > 0 else 0.0
        )
        if capacity_fade > 0:
            stored -= aging_energy_unavailable
            available_capacity -= capacity_fade

        storage_change = stored - stored_before
        energy_residual = (
            charge - discharge - storage_change - conversion_loss
            - aging_energy_unavailable
        )
        thermal_change = thermal_capacity * (temperature - temperature_before)
        thermal_residual = battery_heat - heat_to_ambient - thermal_change

        if available_capacity <= nominal_capacity * ageing.minimum_capacity_fraction + 1e-12:
            status = "END_OF_LIFE"
        rows.append(BatteryLifecycleStep(
            charge_ac_kwh=charge,
            discharge_ac_kwh=discharge,
            stored_energy_kwh=stored,
            available_capacity_kwh=available_capacity,
            soc=stored / available_capacity if available_capacity > 0 else 0.0,
            temperature_c=temperature,
            power_derating_fraction=derating,
            conversion_loss_kwh=conversion_loss,
            external_conversion_loss_kwh=external_loss,
            battery_heat_generated_kwh=battery_heat,
            heat_to_ambient_kwh=heat_to_ambient,
            capacity_fade_kwh=capacity_fade,
            aging_energy_unavailable_kwh=aging_energy_unavailable,
            equivalent_full_cycles_increment=efc,
            energy_balance_residual_kwh=energy_residual,
            thermal_balance_residual_kwh=thermal_residual,
            status=status,
        ))

    return BatteryLifecycleSimulation(
        steps=tuple(rows),
        final_soc=rows[-1].soc if rows else battery.initial_soc,
        final_temperature_c=temperature,
        final_available_capacity_kwh=available_capacity,
        total_charge_ac_kwh=sum(row.charge_ac_kwh for row in rows),
        total_discharge_ac_kwh=sum(row.discharge_ac_kwh for row in rows),
        total_conversion_loss_kwh=sum(row.conversion_loss_kwh for row in rows),
        total_external_conversion_loss_kwh=sum(
            row.external_conversion_loss_kwh for row in rows
        ),
        total_battery_heat_generated_kwh=sum(row.battery_heat_generated_kwh for row in rows),
        total_heat_to_ambient_kwh=sum(row.heat_to_ambient_kwh for row in rows),
        total_capacity_fade_kwh=nominal_capacity - available_capacity,
        total_aging_energy_unavailable_kwh=sum(
            row.aging_energy_unavailable_kwh for row in rows
        ),
        equivalent_full_cycles=sum(row.equivalent_full_cycles_increment for row in rows),
        max_abs_energy_balance_residual_kwh=max(
            (abs(row.energy_balance_residual_kwh) for row in rows), default=0.0
        ),
        max_abs_thermal_balance_residual_kwh=max(
            (abs(row.thermal_balance_residual_kwh) for row in rows), default=0.0
        ),
    )
