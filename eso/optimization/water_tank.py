"""oemof coupling for ESO's stratified water tank with mandatory physical replay.

The LP carries one temperature state per vertical node. Its linear transition
uses the same explicit conduction substeps and standing-loss equation as the
chronological ESO model. The replay is authoritative and rejects mismatches.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil, isfinite

import numpy as np

from eso.water_tank_stratified import (
    StratifiedWaterTankSimulation,
    StratifiedWaterTankSpec,
    simulate_stratified_water_tank,
)


@dataclass(frozen=True)
class WaterTankOptimizationSpec:
    """Explicit thermal-storage dispatch contract; all powers are kW_th."""

    tank: StratifiedWaterTankSpec
    ambient_temperature_c: Sequence[float]
    max_charge_kw_th: float
    max_discharge_kw_th: float
    convergence_tolerance_c: float = 1e-6

    def validate(self, n: int) -> dict[str, np.ndarray]:
        self.tank.validate()
        ambient = np.asarray(self.ambient_temperature_c, dtype=float)
        if ambient.shape != (n,) or not np.isfinite(ambient).all():
            raise ValueError(
                f"water tank ambient_temperature_c must contain {n} finite hourly values"
            )
        if np.any(ambient > self.tank.minimum_temperature_c):
            raise ValueError(
                "water tank ambient_temperature_c must not exceed minimum_temperature_c "
                "for the exact linear standing-loss formulation"
            )
        if any(
            lower > upper
            for lower, upper in zip(
                self.tank.initial_node_temperatures_c,
                self.tank.initial_node_temperatures_c[1:],
            )
        ):
            raise ValueError(
                "water tank initial temperatures must be stably stratified "
                "from bottom to top"
            )
        for name, value in (
            ("max_charge_kw_th", self.max_charge_kw_th),
            ("max_discharge_kw_th", self.max_discharge_kw_th),
        ):
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if not isfinite(self.convergence_tolerance_c) or self.convergence_tolerance_c <= 0:
            raise ValueError("convergence_tolerance_c must be finite and > 0")

        node_capacity = self.tank.node_heat_capacity_kwh_k
        ua = self.tank.node_ambient_ua_w_k or (0.0,) * self.tank.node_count
        loss_fractions = np.asarray(ua, dtype=float) / (1000.0 * node_capacity)
        no_clamp = ambient >= self.tank.minimum_temperature_c - 1e-9
        if np.any((loss_fractions[None, :] > 1.0 + 1e-12) & no_clamp[:, None]):
            raise ValueError(
                "water tank UA loss is too large for the unclamped hourly regime; "
                "reduce the timestep or revise the UA model"
            )
        return {"ambient_temperature_c": ambient}


@dataclass(frozen=True)
class WaterTankDispatchReplay:
    charge_power_kw_th: np.ndarray
    discharge_power_kw_th: np.ndarray
    node_temperatures_c: np.ndarray
    stored_energy_kwh_th: np.ndarray
    standing_loss_kwh_th: np.ndarray
    simulation: StratifiedWaterTankSimulation
    max_abs_temperature_error_c: float


def _conduction_matrix(tank: StratifiedWaterTankSpec, timestep_hours: float) -> np.ndarray:
    """Exact linear map for the physical model's explicit conduction substeps."""
    count = tank.node_count
    capacity = tank.node_heat_capacity_kwh_k
    fourier = tank.inter_node_conductance_w_k * timestep_hours / (1000.0 * capacity)
    substeps = max(1, ceil(2.0 * fourier))
    if substeps > 10000:
        raise ValueError(
            "water tank conduction requires over 10000 stability substeps; "
            "reduce timestep or conductance"
        )
    substep_hours = timestep_hours / substeps
    matrix = np.zeros((count, count), dtype=float)
    for column in range(count):
        temperatures = np.zeros(count, dtype=float)
        temperatures[column] = 1.0
        for _ in range(substeps):
            changes = np.zeros(count, dtype=float)
            for lower in range(count - 1):
                transfer = (
                    (temperatures[lower] - temperatures[lower + 1])
                    * tank.inter_node_conductance_w_k
                    * substep_hours
                    / 1000.0
                )
                changes[lower] -= transfer
                changes[lower + 1] += transfer
            temperatures += changes / capacity
        matrix[:, column] = temperatures
    return matrix


def add_water_tank_components(solph, heat_bus, spec: WaterTankOptimizationSpec):
    """Create per-node heat-bus charge sinks and discharge sources."""
    charges = []
    discharges = []
    for node in range(spec.tank.node_count):
        charges.append(
            solph.components.Sink(
                label=f"water_tank_charge_{node}",
                inputs={heat_bus: solph.Flow(nominal_capacity=spec.max_charge_kw_th)},
            )
        )
        discharges.append(
            solph.components.Source(
                label=f"water_tank_discharge_{node}",
                outputs={heat_bus: solph.Flow(nominal_capacity=spec.max_discharge_kw_th)},
            )
        )
    return charges, discharges


def add_water_tank_constraints(
    model,
    po,
    heat_bus,
    components,
    spec: WaterTankOptimizationSpec,
    ambient_temperature_c: np.ndarray,
    *,
    timestep_hours: float = 1.0,
    heater_inputs_by_node=None,
) -> None:
    """Add node temperatures, stratification, losses and charge/discharge modes.

    ``heater_inputs_by_node`` contains (electricity_bus, heater_sink, efficiency)
    tuples. Their electrical input is converted directly into node heat, without
    routing DC power through the AC/thermal buses.
    """
    tank = spec.tank
    count = tank.node_count
    capacity = tank.node_heat_capacity_kwh_k
    ua = tank.node_ambient_ua_w_k or (0.0,) * count
    conduction = _conduction_matrix(tank, timestep_hours)
    charges, discharges = components
    clamp_indices = [
        (t, node)
        for t, ambient in enumerate(ambient_temperature_c)
        if ambient < tank.minimum_temperature_c - 1e-9
        for node in range(count)
        if ua[node] > 0.0
    ]
    clamp_index_set = set(clamp_indices)

    model.WaterTankTemperature = po.Var(
        model.TIMESTEPS,
        range(count),
        bounds=(tank.minimum_temperature_c, tank.maximum_temperature_c),
    )
    model.WaterTankMode = po.Var(model.TIMESTEPS, domain=po.Binary)
    model.WaterTankStandingLoss = po.Var(
        model.TIMESTEPS, range(count), domain=po.NonNegativeReals
    )
    model.WaterTankLossClampIndices = po.Set(dimen=2, initialize=clamp_indices)
    model.WaterTankLossBranch = po.Var(
        model.WaterTankLossClampIndices, domain=po.Binary
    )

    def conductive_state(m, t, node):
        previous = [
            tank.initial_node_temperatures_c[index]
            if t == 0 else m.WaterTankTemperature[t - 1, index]
            for index in range(count)
        ]
        return sum(
            float(conduction[node, index]) * previous[index]
            for index in range(count)
        )

    def raw_loss(m, t, node):
        return (
            float(ua[node])
            * (conductive_state(m, t, node) - float(ambient_temperature_c[t]))
            * timestep_hours
            / 1000.0
        )

    def available_loss(m, t, node):
        return (
            conductive_state(m, t, node) - tank.minimum_temperature_c
        ) * capacity

    def loss_upper_raw_rule(m, t, node):
        return m.WaterTankStandingLoss[t, node] <= raw_loss(m, t, node)

    def loss_upper_available_rule(m, t, node):
        return m.WaterTankStandingLoss[t, node] <= available_loss(m, t, node)

    def loss_lower_raw_rule(m, t, node):
        loss = m.WaterTankStandingLoss[t, node]
        raw = raw_loss(m, t, node)
        if (t, node) not in clamp_index_set:
            return loss == raw
        big_m = max(
            float(ua[node])
            * (tank.maximum_temperature_c - float(ambient_temperature_c[t]))
            * timestep_hours / 1000.0,
            (tank.maximum_temperature_c - tank.minimum_temperature_c) * capacity,
        )
        return loss >= raw - big_m * (1 - m.WaterTankLossBranch[t, node])

    def loss_lower_available_rule(m, t, node):
        if (t, node) not in clamp_index_set:
            return po.Constraint.Skip
        big_m = max(
            float(ua[node])
            * (tank.maximum_temperature_c - float(ambient_temperature_c[t]))
            * timestep_hours / 1000.0,
            (tank.maximum_temperature_c - tank.minimum_temperature_c) * capacity,
        )
        return m.WaterTankStandingLoss[t, node] >= (
            available_loss(m, t, node)
            - big_m * m.WaterTankLossBranch[t, node]
        )

    model.WaterTankLossUpperRaw = po.Constraint(
        model.TIMESTEPS, range(count), rule=loss_upper_raw_rule
    )
    model.WaterTankLossUpperAvailable = po.Constraint(
        model.TIMESTEPS, range(count), rule=loss_upper_available_rule
    )
    model.WaterTankLossLowerRaw = po.Constraint(
        model.TIMESTEPS, range(count), rule=loss_lower_raw_rule
    )
    model.WaterTankLossLowerAvailable = po.Constraint(
        model.TIMESTEPS, range(count), rule=loss_lower_available_rule
    )

    def state_rule(m, t, node):
        charge = m.flow[(heat_bus, charges[node]), t]
        if heater_inputs_by_node is not None:
            charge += sum(
                m.flow[(bus, sink), t] * efficiency
                for bus, sink, efficiency in heater_inputs_by_node[node]
            )
        discharge = m.flow[(discharges[node], heat_bus), t]
        return m.WaterTankTemperature[t, node] == (
            conductive_state(m, t, node)
            - m.WaterTankStandingLoss[t, node] / capacity
            + (charge - discharge) * timestep_hours / capacity
        )

    model.WaterTankStateBalance = po.Constraint(
        model.TIMESTEPS, range(count), rule=state_rule
    )
    model.WaterTankStratification = po.Constraint(
        model.TIMESTEPS,
        range(count - 1),
        rule=lambda m, t, node: (
            m.WaterTankTemperature[t, node]
            <= m.WaterTankTemperature[t, node + 1]
        ),
    )
    def total_charge_rule(m, t):
        heat_bus_charge = sum(
            m.flow[(heat_bus, component), t] for component in charges
        )
        heater_charge = 0.0
        if heater_inputs_by_node is not None:
            heater_charge = sum(
                m.flow[(bus, sink), t] * efficiency
                for node_inputs in heater_inputs_by_node
                for bus, sink, efficiency in node_inputs
            )
        return heat_bus_charge + heater_charge <= (
            spec.max_charge_kw_th * m.WaterTankMode[t]
        )

    model.WaterTankChargeLimit = po.Constraint(
        model.TIMESTEPS, rule=total_charge_rule
    )
    model.WaterTankDischargeLimit = po.Constraint(
        model.TIMESTEPS,
        rule=lambda m, t: sum(
            m.flow[(component, heat_bus), t] for component in discharges
        ) <= spec.max_discharge_kw_th * (1 - m.WaterTankMode[t]),
    )

def replay_water_tank_dispatch(
    flows,
    model,
    heat_bus,
    components,
    spec: WaterTankOptimizationSpec,
    ambient_temperature_c: np.ndarray,
    *,
    timestep_hours: float = 1.0,
    heater_heat_kw_th: np.ndarray | None = None,
) -> WaterTankDispatchReplay:
    """Replay the optimized per-node schedule and reject non-physical plans."""
    from pyomo.environ import value as pyomo_value

    charges, discharges = components
    n = len(ambient_temperature_c)
    count = spec.tank.node_count
    charge = np.column_stack(
        [flows[(heat_bus, component)].to_numpy(dtype=float) for component in charges]
    )
    discharge = np.column_stack(
        [flows[(component, heat_bus)].to_numpy(dtype=float) for component in discharges]
    )
    if charge.shape != (n, count) or discharge.shape != (n, count):
        raise RuntimeError("Water tank optimizer returned invalid per-node flow dimensions")
    if not np.isfinite(charge).all() or not np.isfinite(discharge).all():
        raise RuntimeError("Water tank optimizer returned non-finite per-node flows")
    if np.min(charge) < -1e-8 or np.min(discharge) < -1e-8:
        raise RuntimeError("Water tank optimizer returned materially negative thermal flow")
    # Remove only solver feasibility noise before physical replay. The LP
    # variables are non-negative; HiGHS can report tiny negative residuals.
    charge = np.maximum(charge, 0.0)
    discharge = np.maximum(discharge, 0.0)
    if heater_heat_kw_th is not None:
        heater_heat = np.asarray(heater_heat_kw_th, dtype=float)
        if heater_heat.shape != (n, count) or not np.isfinite(heater_heat).all():
            raise RuntimeError("Electric-heater thermal injection has invalid dimensions or values")
        if np.any(heater_heat < -1e-10):
            raise RuntimeError("Electric-heater thermal injection cannot be negative")
        charge = charge + heater_heat

    predicted = np.asarray(
        [
            [float(pyomo_value(model.WaterTankTemperature[t, node])) for node in range(count)]
            for t in model.TIMESTEPS
        ],
        dtype=float,
    )
    simulation = simulate_stratified_water_tank(
        charge.tolist(),
        discharge.tolist(),
        spec.tank,
        ambient_temperature_c=ambient_temperature_c,
        timestep_hours=timestep_hours,
    )
    actual = np.asarray(
        [hour.node_temperatures_c for hour in simulation.hours], dtype=float
    )
    temperature_error = float(np.max(np.abs(predicted - actual))) if n else 0.0
    tolerance = spec.convergence_tolerance_c
    if (
        temperature_error > tolerance
        or simulation.total_rejected_charge_kwh_th > tolerance
        or simulation.total_unmet_discharge_kwh_th > tolerance
        or simulation.max_abs_balance_residual_kwh_th > 1e-8
    ):
        raise RuntimeError(
            "Optimized water-tank schedule failed physical replay "
            f"(temperature error {temperature_error:.6g} °C, "
            f"rejected charge {simulation.total_rejected_charge_kwh_th:.6g} kWh_th, "
            f"unmet discharge {simulation.total_unmet_discharge_kwh_th:.6g} kWh_th)"
        )
    return WaterTankDispatchReplay(
        charge_power_kw_th=charge,
        discharge_power_kw_th=discharge,
        node_temperatures_c=actual,
        stored_energy_kwh_th=np.asarray(
            [hour.stored_energy_kwh_th for hour in simulation.hours], dtype=float
        ),
        standing_loss_kwh_th=np.asarray(
            [hour.standing_loss_kwh_th for hour in simulation.hours], dtype=float
        ),
        simulation=simulation,
        max_abs_temperature_error_c=temperature_error,
    )
