"""Log-mean temperature-difference heat exchanger model.

Single-phase, steady-state, constant heat-capacity-rate model. The solver
uses the LMTD relation with a bounded bisection solve for heat duty and
explicit terminal pinch constraints.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log


@dataclass(frozen=True)
class HeatExchangerResult:
    heat_transfer_w: float
    hot_outlet_temperature_c: float
    cold_outlet_temperature_c: float
    lmtd_k: float
    hot_end_temperature_difference_k: float
    cold_end_temperature_difference_k: float
    minimum_approach_k: float
    effectiveness: float
    hot_side_energy_residual_w: float
    cold_side_energy_residual_w: float
    limiting_reason: str


def _lmtd(delta_t_1_k: float, delta_t_2_k: float) -> float:
    if delta_t_1_k <= 0 or delta_t_2_k <= 0:
        raise ValueError("LMTD terminal temperature differences must be > 0")
    if abs(delta_t_1_k - delta_t_2_k) <= 1e-10 * max(delta_t_1_k, delta_t_2_k):
        return 0.5 * (delta_t_1_k + delta_t_2_k)
    return (delta_t_1_k - delta_t_2_k) / log(delta_t_1_k / delta_t_2_k)


def _terminal_differences(
    heat_w: float,
    hot_inlet_c: float,
    cold_inlet_c: float,
    hot_capacity_rate_w_k: float,
    cold_capacity_rate_w_k: float,
    flow_arrangement: str,
) -> tuple[float, float, float, float]:
    hot_out = hot_inlet_c - heat_w / hot_capacity_rate_w_k
    cold_out = cold_inlet_c + heat_w / cold_capacity_rate_w_k
    if flow_arrangement == "counterflow":
        delta_1 = hot_inlet_c - cold_out
        delta_2 = hot_out - cold_inlet_c
    else:
        delta_1 = hot_inlet_c - cold_inlet_c
        delta_2 = hot_out - cold_out
    return delta_1, delta_2, hot_out, cold_out


def calculate_lmtd_heat_exchanger(
    hot_inlet_temperature_c: float,
    cold_inlet_temperature_c: float,
    hot_mass_flow_kg_s: float,
    cold_mass_flow_kg_s: float,
    hot_specific_heat_j_kg_k: float,
    cold_specific_heat_j_kg_k: float,
    ua_w_k: float,
    *,
    flow_arrangement: str = "counterflow",
    minimum_approach_k: float = 0.0,
    maximum_heat_transfer_w: float | None = None,
) -> HeatExchangerResult:
    """Calculate single-phase heat transfer from LMTD and UA.

    All temperatures may be in °C because only temperature differences are
    used. Heat-capacity rates are m_dot * cp in W/K. The function does not
    model phase change, variable cp, axial wall capacitance, or pressure drop.
    """
    inputs = (
        hot_inlet_temperature_c,
        cold_inlet_temperature_c,
        hot_mass_flow_kg_s,
        cold_mass_flow_kg_s,
        hot_specific_heat_j_kg_k,
        cold_specific_heat_j_kg_k,
        ua_w_k,
        minimum_approach_k,
    )
    if any(not isfinite(value) for value in inputs):
        raise ValueError("heat exchanger inputs must be finite")
    if hot_mass_flow_kg_s <= 0 or cold_mass_flow_kg_s <= 0:
        raise ValueError("both mass flow rates must be > 0")
    if hot_specific_heat_j_kg_k <= 0 or cold_specific_heat_j_kg_k <= 0:
        raise ValueError("both specific heat capacities must be > 0")
    if ua_w_k < 0 or minimum_approach_k < 0:
        raise ValueError("UA and minimum approach must be >= 0")
    if maximum_heat_transfer_w is not None and (
        not isfinite(maximum_heat_transfer_w) or maximum_heat_transfer_w < 0
    ):
        raise ValueError("maximum_heat_transfer_w must be finite and >= 0")
    if flow_arrangement not in {"counterflow", "parallel"}:
        raise ValueError("flow_arrangement must be 'counterflow' or 'parallel'")

    delta_in = hot_inlet_temperature_c - cold_inlet_temperature_c
    hot_capacity = hot_mass_flow_kg_s * hot_specific_heat_j_kg_k
    cold_capacity = cold_mass_flow_kg_s * cold_specific_heat_j_kg_k
    maximum_thermodynamic_duty = min(hot_capacity, cold_capacity) * max(delta_in, 0.0)

    if delta_in <= 0 or ua_w_k == 0 or maximum_thermodynamic_duty == 0:
        return HeatExchangerResult(
            0.0, hot_inlet_temperature_c, cold_inlet_temperature_c,
            0.0, max(delta_in, 0.0), max(delta_in, 0.0),
            max(delta_in, 0.0), 0.0, 0.0, 0.0, "no_temperature_drive_or_UA"
        )

    duty_cap = maximum_thermodynamic_duty
    if maximum_heat_transfer_w is not None:
        duty_cap = min(duty_cap, maximum_heat_transfer_w)

    # Find the largest duty that respects the terminal minimum approach.
    if minimum_approach_k > 0:
        def pinch_margin(q: float) -> float:
            d1, d2, _, _ = _terminal_differences(
                q, hot_inlet_temperature_c, cold_inlet_temperature_c,
                hot_capacity, cold_capacity, flow_arrangement
            )
            return min(d1, d2) - minimum_approach_k

        if pinch_margin(0.0) <= 0:
            duty_cap = 0.0
        elif pinch_margin(duty_cap) < 0:
            lo, hi = 0.0, duty_cap
            for _ in range(100):
                mid = 0.5 * (lo + hi)
                if pinch_margin(mid) >= 0:
                    lo = mid
                else:
                    hi = mid
            duty_cap = lo

    if duty_cap <= 0:
        zero_limit_reason = (
            "maximum_heat_transfer_limit"
            if maximum_heat_transfer_w == 0
            else "minimum_approach_limit"
        )
        return HeatExchangerResult(
            0.0, hot_inlet_temperature_c, cold_inlet_temperature_c,
            0.0, delta_in, delta_in, delta_in, 0.0, 0.0, 0.0,
            zero_limit_reason
        )

    def residual(q: float) -> float:
        d1, d2, _, _ = _terminal_differences(
            q, hot_inlet_temperature_c, cold_inlet_temperature_c,
            hot_capacity, cold_capacity, flow_arrangement
        )
        if d1 <= 0 or d2 <= 0:
            return q
        return q - ua_w_k * _lmtd(d1, d2)

    if residual(duty_cap) <= 0:
        duty = duty_cap
        limiting_reason = (
            "maximum_heat_transfer_limit"
            if maximum_heat_transfer_w is not None
            and maximum_heat_transfer_w <= duty_cap
            else "minimum_approach_limit_or_thermodynamic_limit"
        )
    else:
        lo, hi = 0.0, duty_cap
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if residual(mid) <= 0:
                lo = mid
            else:
                hi = mid
        duty = 0.5 * (lo + hi)
        limiting_reason = "UA_LMTD"

    d1, d2, hot_out, cold_out = _terminal_differences(
        duty, hot_inlet_temperature_c, cold_inlet_temperature_c,
        hot_capacity, cold_capacity, flow_arrangement
    )
    lmtd = _lmtd(d1, d2)
    effectiveness = duty / maximum_thermodynamic_duty
    hot_residual = hot_capacity * (hot_inlet_temperature_c - hot_out) - duty
    cold_residual = cold_capacity * (cold_out - cold_inlet_temperature_c) - duty
    return HeatExchangerResult(
        heat_transfer_w=duty,
        hot_outlet_temperature_c=hot_out,
        cold_outlet_temperature_c=cold_out,
        lmtd_k=lmtd,
        hot_end_temperature_difference_k=d1,
        cold_end_temperature_difference_k=d2,
        minimum_approach_k=min(d1, d2),
        effectiveness=effectiveness,
        hot_side_energy_residual_w=hot_residual,
        cold_side_energy_residual_w=cold_residual,
        limiting_reason=limiting_reason,
    )
