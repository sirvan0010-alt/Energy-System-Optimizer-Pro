"""Vendor-neutral modular sand thermal plant dispatch (screening model).

Coordinates independent thermal-storage modules behind one shared secondary-
side heat exchanger and shared auxiliaries. This aggregate plant model is for
hourly dispatch, not a replacement for the transient packed-bed solver.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


def _finite_nonnegative(name: str, value: float) -> None:
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and >= 0")


@dataclass(frozen=True)
class SandThermalModuleSpec:
    module_id: str
    usable_capacity_kwh_th: float
    minimum_temperature_c: float
    maximum_temperature_c: float
    maximum_charge_kw_th: float
    maximum_discharge_kw_th: float
    charge_efficiency: float = 0.99
    discharge_efficiency: float = 0.98
    standing_loss_fraction_per_day: float = 0.005
    initial_temperature_c: float | None = None

    def validate(self) -> None:
        if not self.module_id.strip():
            raise ValueError("module_id must not be empty")
        if not isfinite(self.usable_capacity_kwh_th) or self.usable_capacity_kwh_th <= 0:
            raise ValueError("usable_capacity_kwh_th must be finite and > 0")
        for name in ("minimum_temperature_c", "maximum_temperature_c"):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if self.maximum_temperature_c <= self.minimum_temperature_c:
            raise ValueError("maximum_temperature_c must exceed minimum_temperature_c")
        _finite_nonnegative("maximum_charge_kw_th", self.maximum_charge_kw_th)
        _finite_nonnegative("maximum_discharge_kw_th", self.maximum_discharge_kw_th)
        if not 0 < self.charge_efficiency <= 1:
            raise ValueError("charge_efficiency must be in (0, 1]")
        if not 0 < self.discharge_efficiency <= 1:
            raise ValueError("discharge_efficiency must be in (0, 1]")
        if not 0 <= self.standing_loss_fraction_per_day < 1:
            raise ValueError("standing_loss_fraction_per_day must be in [0, 1)")
        if self.initial_temperature_c is not None and not (
            self.minimum_temperature_c <= self.initial_temperature_c <= self.maximum_temperature_c
        ):
            raise ValueError("initial_temperature_c must be within module temperature limits")

    @property
    def initial_energy_kwh_th(self) -> float:
        if self.initial_temperature_c is None:
            return 0.0
        return self.usable_capacity_kwh_th * (
            self.initial_temperature_c - self.minimum_temperature_c
        ) / (self.maximum_temperature_c - self.minimum_temperature_c)


@dataclass(frozen=True)
class SharedHeatExchangerSpec:
    ua_kw_per_k: float
    maximum_heat_transfer_kw_th: float
    minimum_approach_temperature_k: float
    secondary_mass_flow_kg_s: float
    secondary_specific_heat_kj_kg_k: float = 4.18
    maximum_supply_temperature_c: float = 60.0
    pump_power_kw_e: float = 0.05
    fan_power_kw_e: float = 0.0

    def validate(self) -> None:
        for name in (
            "ua_kw_per_k",
            "maximum_heat_transfer_kw_th",
            "secondary_mass_flow_kg_s",
            "secondary_specific_heat_kj_kg_k",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in (
            "minimum_approach_temperature_k",
            "pump_power_kw_e",
            "fan_power_kw_e",
        ):
            _finite_nonnegative(name, getattr(self, name))
        if not isfinite(self.maximum_supply_temperature_c):
            raise ValueError("maximum_supply_temperature_c must be finite")


@dataclass(frozen=True)
class SandThermalPlantSpec:
    modules: tuple[SandThermalModuleSpec, ...]
    heat_exchanger: SharedHeatExchangerSpec

    def validate(self) -> None:
        if not self.modules:
            raise ValueError("At least one thermal storage module is required")
        ids = [module.module_id for module in self.modules]
        if len(set(ids)) != len(ids):
            raise ValueError("module_id values must be unique")
        for module in self.modules:
            module.validate()
        self.heat_exchanger.validate()


@dataclass(frozen=True)
class SandThermalPlantState:
    module_energy_kwh_th: tuple[float, ...]


@dataclass(frozen=True)
class SandThermalPlantStep:
    state: SandThermalPlantState
    charge_input_kwh_th: float
    charge_conversion_loss_kwh_th: float
    heat_delivered_kwh_th: float
    discharge_conversion_loss_kwh_th: float
    standing_loss_kwh_th: float
    storage_change_kwh_th: float
    auxiliary_electricity_kwh_e: float
    heat_exchanger_limit_kw_th: float
    secondary_supply_temperature_c: float
    energy_balance_residual_kwh_th: float
    status: str


def initial_plant_state(spec: SandThermalPlantSpec) -> SandThermalPlantState:
    spec.validate()
    return SandThermalPlantState(tuple(m.initial_energy_kwh_th for m in spec.modules))


def _module_temperature(module: SandThermalModuleSpec, energy_kwh: float) -> float:
    fraction = min(1.0, max(0.0, energy_kwh / module.usable_capacity_kwh_th))
    return module.minimum_temperature_c + fraction * (
        module.maximum_temperature_c - module.minimum_temperature_c
    )


def dispatch_thermal_plant_step(
    spec: SandThermalPlantSpec,
    state: SandThermalPlantState,
    *,
    source_surplus_kw_th: float,
    heat_demand_kw_th: float,
    secondary_return_temperature_c: float,
    timestep_hours: float = 1.0,
) -> SandThermalPlantStep:
    """Charge from surplus or discharge to demand through the shared exchanger.

    source_surplus_kw_th is surplus after direct source-to-load heat has been
    served. Charging and discharging are mutually exclusive within an interval.
    """
    spec.validate()
    if len(state.module_energy_kwh_th) != len(spec.modules):
        raise ValueError("State module count does not match plant specification")
    for name, value in (
        ("source_surplus_kw_th", source_surplus_kw_th),
        ("heat_demand_kw_th", heat_demand_kw_th),
        ("secondary_return_temperature_c", secondary_return_temperature_c),
        ("timestep_hours", timestep_hours),
    ):
        if not isfinite(value):
            raise ValueError(f"{name} must be finite")
    if source_surplus_kw_th < 0 or heat_demand_kw_th < 0 or timestep_hours <= 0:
        raise ValueError("Source and demand must be >= 0; timestep_hours must be > 0")

    before = list(state.module_energy_kwh_th)
    energy = before.copy()
    standing_loss = 0.0
    retained_before: list[float] = []
    for i, module in enumerate(spec.modules):
        if not 0 <= energy[i] <= module.usable_capacity_kwh_th:
            raise ValueError(f"Stored energy for module {module.module_id} is out of bounds")
        retained = energy[i] * (1.0 - module.standing_loss_fraction_per_day) ** (
            timestep_hours / 24.0
        )
        standing_loss += energy[i] - retained
        retained_before.append(retained)
        energy[i] = retained

    charge_input = 0.0
    delivered = 0.0
    hx_limit = 0.0
    active = False
    hx = spec.heat_exchanger

    if heat_demand_kw_th > 0:
        hot_temperature = max(
            _module_temperature(module, energy[i])
            for i, module in enumerate(spec.modules)
        )
        driving_delta = max(
            0.0,
            hot_temperature - secondary_return_temperature_c
            - hx.minimum_approach_temperature_k,
        )
        flow_limit = (
            hx.secondary_mass_flow_kg_s
            * hx.secondary_specific_heat_kj_kg_k
            * max(0.0, hx.maximum_supply_temperature_c - secondary_return_temperature_c)
        )
        hx_limit = min(
            hx.maximum_heat_transfer_kw_th,
            hx.ua_kw_per_k * driving_delta,
            flow_limit,
        )
        remaining_kwh = min(heat_demand_kw_th, hx_limit) * timestep_hours
        for i, module in enumerate(spec.modules):
            module_temp = _module_temperature(module, energy[i])
            module_driving_delta = max(
                0.0,
                module_temp - secondary_return_temperature_c
                - hx.minimum_approach_temperature_k,
            )
            module_hx_limit = min(
                hx.maximum_heat_transfer_kw_th,
                hx.ua_kw_per_k * module_driving_delta,
                flow_limit,
            )
            if module_hx_limit <= 0:
                continue
            delivered_from_module = min(
                module.maximum_discharge_kw_th * timestep_hours,
                module_hx_limit * timestep_hours,
                energy[i] * module.discharge_efficiency,
                remaining_kwh,
            )
            delivered += delivered_from_module
            energy[i] -= delivered_from_module / module.discharge_efficiency
            remaining_kwh -= delivered_from_module
            if remaining_kwh <= 1e-12:
                break
        active = delivered > 0
    elif source_surplus_kw_th > 0:
        remaining_input = source_surplus_kw_th * timestep_hours
        for i, module in enumerate(spec.modules):
            accepted_input = min(
                module.maximum_charge_kw_th * timestep_hours,
                max(0.0, module.usable_capacity_kwh_th - energy[i])
                / module.charge_efficiency,
                remaining_input,
            )
            energy[i] += accepted_input * module.charge_efficiency
            charge_input += accepted_input
            remaining_input -= accepted_input
            if remaining_input <= 1e-12:
                break
        active = charge_input > 0

    auxiliary = (
        (hx.pump_power_kw_e + hx.fan_power_kw_e) * timestep_hours
        if active else 0.0
    )
    storage_change = sum(energy) - sum(before)
    charge_stored = 0.0
    discharge_withdrawn = 0.0
    for i in range(len(spec.modules)):
        delta_after_standing_loss = energy[i] - retained_before[i]
        if delta_after_standing_loss > 0:
            charge_stored += delta_after_standing_loss
        elif delta_after_standing_loss < 0:
            discharge_withdrawn += -delta_after_standing_loss
    charge_conversion_loss = max(0.0, charge_input - charge_stored)
    discharge_conversion_loss = max(0.0, discharge_withdrawn - delivered)
    # Full thermal-domain balance: source input is split into stored energy
    # and charge loss; withdrawn storage energy is split into delivered heat
    # and discharge loss. Standing losses and the net storage change close
    # the balance. Auxiliary electricity is accounted separately.
    residual = (
        charge_input
        - charge_conversion_loss
        - delivered
        - discharge_conversion_loss
        - standing_loss
        - storage_change
    )

    supply_temperature = secondary_return_temperature_c
    if delivered > 0:
        supply_temperature += (
            delivered / timestep_hours
            / (hx.secondary_mass_flow_kg_s * hx.secondary_specific_heat_kj_kg_k)
        )
    return SandThermalPlantStep(
        state=SandThermalPlantState(tuple(energy)),
        charge_input_kwh_th=charge_input,
        charge_conversion_loss_kwh_th=charge_conversion_loss,
        heat_delivered_kwh_th=delivered,
        discharge_conversion_loss_kwh_th=discharge_conversion_loss,
        standing_loss_kwh_th=standing_loss,
        storage_change_kwh_th=storage_change,
        auxiliary_electricity_kwh_e=auxiliary,
        heat_exchanger_limit_kw_th=hx_limit,
        secondary_supply_temperature_c=supply_temperature,
        energy_balance_residual_kwh_th=residual,
        status="OK" if abs(residual) <= 1e-9 else "ENERGY_BALANCE_ERROR",
    )
