"""Multi-node vertical hot-water storage with explicit thermal stratification.

Nodes are equal-volume layers ordered bottom-to-top. The model accepts
per-node thermal charge/discharge powers and node-to-ambient UA values.
Adjacent-node conduction and buoyancy-driven inversion mixing are included.
This is a thermal-state model, not a hydraulic pipe/coil or DHW hygiene design.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil, isfinite

from .contracts import energy_balance_residual_kwh


@dataclass(frozen=True)
class StratifiedWaterTankSpec:
    volume_litres: float
    node_count: int
    minimum_temperature_c: float
    maximum_temperature_c: float
    initial_node_temperatures_c: tuple[float, ...]
    water_density_kg_m3: float = 1000.0
    specific_heat_kj_kg_k: float = 4.186
    node_ambient_ua_w_k: tuple[float, ...] = ()
    inter_node_conductance_w_k: float = 0.0

    def validate(self) -> None:
        numeric = (
            self.volume_litres, self.water_density_kg_m3,
            self.specific_heat_kj_kg_k, self.minimum_temperature_c,
            self.maximum_temperature_c, self.inter_node_conductance_w_k,
            *self.initial_node_temperatures_c, *self.node_ambient_ua_w_k,
        )
        if any(not isfinite(value) for value in numeric):
            raise ValueError("Tank parameters must be finite")
        if self.volume_litres <= 0 or self.water_density_kg_m3 <= 0:
            raise ValueError("Tank volume and water density must be > 0")
        if self.specific_heat_kj_kg_k <= 0:
            raise ValueError("Water specific heat must be > 0")
        if self.node_count < 2:
            raise ValueError("Stratified tank requires at least two nodes")
        if len(self.initial_node_temperatures_c) != self.node_count:
            raise ValueError("Initial temperature count must equal node_count")
        if self.node_ambient_ua_w_k and len(self.node_ambient_ua_w_k) != self.node_count:
            raise ValueError("node_ambient_ua_w_k must be empty or match node_count")
        if self.inter_node_conductance_w_k < 0:
            raise ValueError("Inter-node conductance must be >= 0")
        if not self.minimum_temperature_c < self.maximum_temperature_c:
            raise ValueError("Minimum temperature must be below maximum")
        if any(
            not self.minimum_temperature_c <= value <= self.maximum_temperature_c
            for value in self.initial_node_temperatures_c
        ):
            raise ValueError("Initial node temperatures must be within operating limits")
        if any(value < 0 for value in self.node_ambient_ua_w_k):
            raise ValueError("Node UA values must be >= 0")

    @property
    def total_water_mass_kg(self) -> float:
        return self.volume_litres / 1000.0 * self.water_density_kg_m3

    @property
    def node_mass_kg(self) -> float:
        return self.total_water_mass_kg / self.node_count

    @property
    def node_heat_capacity_kwh_k(self) -> float:
        return self.node_mass_kg * self.specific_heat_kj_kg_k / 3600.0


@dataclass(frozen=True)
class StratifiedWaterTankHour:
    node_temperatures_c: tuple[float, ...]
    stored_energy_kwh_th: float
    charged_kwh_th: float
    delivered_kwh_th: float
    standing_loss_kwh_th: float
    rejected_charge_kwh_th: float
    unmet_discharge_kwh_th: float
    inversion_mixing_events: int
    balance_residual_kwh_th: float


@dataclass(frozen=True)
class StratifiedWaterTankSimulation:
    hours: tuple[StratifiedWaterTankHour, ...]
    final_node_temperatures_c: tuple[float, ...]
    total_charged_kwh_th: float
    total_delivered_kwh_th: float
    total_losses_kwh_th: float
    total_rejected_charge_kwh_th: float
    total_unmet_discharge_kwh_th: float
    max_abs_balance_residual_kwh_th: float


def _stored_energy_kwh(
    temperatures_c: Sequence[float],
    minimum_temperature_c: float,
    node_capacity_kwh_k: float,
) -> float:
    return sum(
        max(0.0, temperature - minimum_temperature_c) * node_capacity_kwh_k
        for temperature in temperatures_c
    )


def _mix_temperature_inversions(
    temperatures: list[float],
    node_capacity_kwh_k: float,
) -> int:
    """Pool adjacent unstable equal-mass layers, preserving their total enthalpy.

    This is the pool-adjacent-violators algorithm for a nondecreasing vertical
    temperature profile. Every merged block is assigned its exact arithmetic
    mean, so the result is stable after a finite number of merges rather than
    relying on repeated pairwise averaging to converge asymptotically.
    """
    blocks: list[list[float | int]] = []
    merges = 0
    for index, temperature in enumerate(temperatures):
        blocks.append([index, index, float(temperature), 1])
        while len(blocks) >= 2:
            lower = blocks[-2]
            upper = blocks[-1]
            lower_mean = float(lower[2]) / int(lower[3])
            upper_mean = float(upper[2]) / int(upper[3])
            if lower_mean <= upper_mean:
                break
            blocks.pop()
            blocks.pop()
            blocks.append([
                int(lower[0]),
                int(upper[1]),
                float(lower[2]) + float(upper[2]),
                int(lower[3]) + int(upper[3]),
            ])
            merges += 1

    for start_index, end_index, total_temperature, count in blocks:
        mean_temperature = float(total_temperature) / int(count)
        for index in range(int(start_index), int(end_index) + 1):
            temperatures[index] = mean_temperature
    return merges

def simulate_stratified_water_tank(
    charge_power_kw_th: Sequence[Sequence[float]],
    discharge_power_kw_th: Sequence[Sequence[float]],
    spec: StratifiedWaterTankSpec,
    *,
    ambient_temperature_c: Sequence[float] | float = 20.0,
    timestep_hours: float = 1.0,
    mixing_substeps_per_timestep: int = 1,
) -> StratifiedWaterTankSimulation:
    """Simulate a vertical equal-volume node tank in chronological timesteps.

    Each row in charge/discharge is a per-node thermal power vector in kW_th.
    mixing_substeps_per_timestep applies heat, standing losses, conduction and
    buoyancy inversion mixing repeatedly inside each input interval. This is a
    temporal-resolution control for nodal plume/stratification screening, not
    a CFD or detailed heater-surface convection model.
    """
    spec.validate()
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    if (
        isinstance(mixing_substeps_per_timestep, bool)
        or not isinstance(mixing_substeps_per_timestep, int)
        or mixing_substeps_per_timestep < 1
    ):
        raise ValueError("mixing_substeps_per_timestep must be a positive integer")
    if len(charge_power_kw_th) != len(discharge_power_kw_th):
        raise ValueError("Charge and discharge series must have equal lengths")
    n_steps = len(charge_power_kw_th)
    if isinstance(ambient_temperature_c, (int, float)):
        ambient = [float(ambient_temperature_c)] * n_steps
    else:
        ambient = list(ambient_temperature_c)
    if len(ambient) != n_steps or any(not isfinite(x) for x in ambient):
        raise ValueError("Ambient temperature series must match timesteps and be finite")

    ua = spec.node_ambient_ua_w_k or (0.0,) * spec.node_count
    temperatures = list(spec.initial_node_temperatures_c)
    node_capacity = spec.node_heat_capacity_kwh_k
    rows: list[StratifiedWaterTankHour] = []
    substep_hours = timestep_hours / mixing_substeps_per_timestep

    for step, (charge_row, discharge_row, ambient_c) in enumerate(
        zip(charge_power_kw_th, discharge_power_kw_th, ambient)
    ):
        if len(charge_row) != spec.node_count or len(discharge_row) != spec.node_count:
            raise ValueError(f"Node power vectors at timestep {step} must match node_count")
        if any(
            not isfinite(value) or value < 0
            for value in (*charge_row, *discharge_row)
        ):
            raise ValueError(f"Node powers at timestep {step} must be finite and >= 0")

        stored_before = _stored_energy_kwh(
            temperatures, spec.minimum_temperature_c, node_capacity
        )
        charged = delivered = losses = rejected = unmet = 0.0
        mixing_events = 0

        for _ in range(mixing_substeps_per_timestep):
            # Explicit 1-D diffusion is stable for Fo <= 0.5. The conduction
            # solver substeps independently of the buoyancy/mixing resolution.
            fourier = (
                spec.inter_node_conductance_w_k * substep_hours
                / (1000.0 * node_capacity)
            )
            conduction_substeps = max(1, ceil(2.0 * fourier))
            if conduction_substeps > 10000:
                raise ValueError(
                    "Inter-node conductance/timestep requires over 10000 "
                    "stability substeps; reduce timestep or conductance"
                )
            conduction_dt = substep_hours / conduction_substeps
            for _ in range(conduction_substeps):
                transfers = [
                    (temperatures[lower] - temperatures[lower + 1])
                    * spec.inter_node_conductance_w_k * conduction_dt / 1000.0
                    for lower in range(spec.node_count - 1)
                ]
                changes = [0.0] * spec.node_count
                for lower, transfer in enumerate(transfers):
                    changes[lower] -= transfer
                    changes[lower + 1] += transfer
                for node, change in enumerate(changes):
                    temperatures[node] += change / node_capacity

            # Standing losses are evaluated at the current node temperatures.
            for node in range(spec.node_count):
                loss = (
                    ua[node] * max(0.0, temperatures[node] - ambient_c)
                    * substep_hours / 1000.0
                )
                available = max(
                    0.0, temperatures[node] - spec.minimum_temperature_c
                ) * node_capacity
                loss = min(loss, available)
                temperatures[node] -= loss / node_capacity
                losses += loss

            # Apply constant input powers over the smaller physical substep.
            for node, power in enumerate(charge_row):
                requested = power * substep_hours
                room = max(
                    0.0, spec.maximum_temperature_c - temperatures[node]
                ) * node_capacity
                accepted = min(requested, room)
                temperatures[node] += accepted / node_capacity
                charged += accepted
                rejected += requested - accepted

            for node, power in enumerate(discharge_row):
                requested = power * substep_hours
                available = max(
                    0.0, temperatures[node] - spec.minimum_temperature_c
                ) * node_capacity
                supplied = min(requested, available)
                temperatures[node] -= supplied / node_capacity
                delivered += supplied
                unmet += requested - supplied

            # Apply buoyancy mixing during the interval, not just at its end.
            mixing_events += _mix_temperature_inversions(
                temperatures, node_capacity
            )

        stored_after = _stored_energy_kwh(
            temperatures, spec.minimum_temperature_c, node_capacity
        )
        residual = energy_balance_residual_kwh(
            charged, delivered, stored_after - stored_before, losses
        )
        rows.append(StratifiedWaterTankHour(
            node_temperatures_c=tuple(temperatures),
            stored_energy_kwh_th=stored_after,
            charged_kwh_th=charged,
            delivered_kwh_th=delivered,
            standing_loss_kwh_th=losses,
            rejected_charge_kwh_th=rejected,
            unmet_discharge_kwh_th=unmet,
            inversion_mixing_events=mixing_events,
            balance_residual_kwh_th=residual,
        ))

    return StratifiedWaterTankSimulation(
        hours=tuple(rows),
        final_node_temperatures_c=tuple(temperatures),
        total_charged_kwh_th=sum(row.charged_kwh_th for row in rows),
        total_delivered_kwh_th=sum(row.delivered_kwh_th for row in rows),
        total_losses_kwh_th=sum(row.standing_loss_kwh_th for row in rows),
        total_rejected_charge_kwh_th=sum(row.rejected_charge_kwh_th for row in rows),
        total_unmet_discharge_kwh_th=sum(row.unmet_discharge_kwh_th for row in rows),
        max_abs_balance_residual_kwh_th=max(
            (abs(row.balance_residual_kwh_th) for row in rows), default=0.0
        ),
    )
