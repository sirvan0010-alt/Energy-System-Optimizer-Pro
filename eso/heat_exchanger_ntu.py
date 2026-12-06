"""Effectiveness-NTU cross-check for single-phase heat exchangers.

Constant heat-capacity-rate, steady-state model. The result uses the same
terminal-temperature and pinch conventions as the LMTD implementation so
both methods can be compared independently.
"""
from __future__ import annotations

from math import exp, isfinite, log

from .heat_exchanger import HeatExchangerResult


def calculate_ntu_heat_exchanger(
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
    """Calculate duty from ε-NTU, then enforce terminal pinch and duty caps."""
    values = (
        hot_inlet_temperature_c, cold_inlet_temperature_c,
        hot_mass_flow_kg_s, cold_mass_flow_kg_s,
        hot_specific_heat_j_kg_k, cold_specific_heat_j_kg_k,
        ua_w_k, minimum_approach_k,
    )
    if any(not isfinite(v) for v in values):
        raise ValueError("heat exchanger inputs must be finite")
    if hot_mass_flow_kg_s <= 0 or cold_mass_flow_kg_s <= 0:
        raise ValueError("both mass flow rates must be > 0")
    if hot_specific_heat_j_kg_k <= 0 or cold_specific_heat_j_kg_k <= 0:
        raise ValueError("both specific heat capacities must be > 0")
    if ua_w_k < 0 or minimum_approach_k < 0:
        raise ValueError("UA and minimum approach must be >= 0")
    if flow_arrangement not in {"counterflow", "parallel"}:
        raise ValueError("flow_arrangement must be 'counterflow' or 'parallel'")
    if maximum_heat_transfer_w is not None and (
        not isfinite(maximum_heat_transfer_w) or maximum_heat_transfer_w < 0
    ):
        raise ValueError("maximum_heat_transfer_w must be finite and >= 0")

    delta_in = hot_inlet_temperature_c - cold_inlet_temperature_c
    ch = hot_mass_flow_kg_s * hot_specific_heat_j_kg_k
    cc = cold_mass_flow_kg_s * cold_specific_heat_j_kg_k
    cmin, cmax = min(ch, cc), max(ch, cc)
    if delta_in <= 0 or ua_w_k == 0:
        return HeatExchangerResult(
            0.0, hot_inlet_temperature_c, cold_inlet_temperature_c,
            0.0, max(delta_in, 0.0), max(delta_in, 0.0),
            max(delta_in, 0.0), 0.0, 0.0, 0.0,
            "no_temperature_drive_or_UA",
        )

    cr = cmin / cmax
    ntu = ua_w_k / cmin
    if flow_arrangement == "counterflow":
        if abs(1.0 - cr) < 1e-10:
            effectiveness = ntu / (1.0 + ntu)
        else:
            e = exp(-ntu * (1.0 - cr))
            effectiveness = (1.0 - e) / (1.0 - cr * e)
    else:
        effectiveness = (
            -__import__("math").expm1(-ntu * (1.0 + cr))
            / (1.0 + cr)
        )

    q_ntu = effectiveness * cmin * delta_in
    q_cap = q_ntu
    if maximum_heat_transfer_w is not None:
        q_cap = min(q_cap, maximum_heat_transfer_w)

    def terminals(q: float) -> tuple[float, float, float, float]:
        hot_out = hot_inlet_temperature_c - q / ch
        cold_out = cold_inlet_temperature_c + q / cc
        if flow_arrangement == "counterflow":
            d1 = hot_inlet_temperature_c - cold_out
            d2 = hot_out - cold_inlet_temperature_c
        else:
            d1 = hot_inlet_temperature_c - cold_inlet_temperature_c
            d2 = hot_out - cold_out
        return d1, d2, hot_out, cold_out

    if minimum_approach_k >= delta_in:
        q_cap = 0.0
    elif minimum_approach_k > 0:
        def margin(q: float) -> float:
            d1, d2, _, _ = terminals(q)
            return min(d1, d2) - minimum_approach_k

        if margin(q_cap) < 0:
            low, high = 0.0, q_cap
            for _ in range(100):
                mid = 0.5 * (low + high)
                if margin(mid) >= 0:
                    low = mid
                else:
                    high = mid
            q_cap = low

    q = max(0.0, q_cap)
    d1, d2, hot_out, cold_out = terminals(q)
    if q <= 0:
        reason = (
            "maximum_heat_transfer_limit"
            if maximum_heat_transfer_w == 0
            else "minimum_approach_limit"
        )
        return HeatExchangerResult(
            0.0, hot_inlet_temperature_c, cold_inlet_temperature_c,
            0.0, delta_in, delta_in, delta_in, 0.0, 0.0, 0.0, reason,
        )
    if d1 <= 0 or d2 <= 0:
        raise ArithmeticError("ε-NTU solution produced a terminal temperature cross")
    lmtd = (
        0.5 * (d1 + d2)
        if abs(d1 - d2) <= 1e-10 * max(d1, d2)
        else (d1 - d2) / log(d1 / d2)
    )
    reason = "epsilon_NTU"
    if maximum_heat_transfer_w is not None and q >= maximum_heat_transfer_w - 1e-8:
        reason = "maximum_heat_transfer_limit"
    elif minimum_approach_k > 0 and min(d1, d2) <= minimum_approach_k + 1e-7:
        reason = "minimum_approach_limit"
    return HeatExchangerResult(
        heat_transfer_w=q,
        hot_outlet_temperature_c=hot_out,
        cold_outlet_temperature_c=cold_out,
        lmtd_k=lmtd,
        hot_end_temperature_difference_k=d1,
        cold_end_temperature_difference_k=d2,
        minimum_approach_k=min(d1, d2),
        effectiveness=q / (cmin * delta_in),
        hot_side_energy_residual_w=ch * (hot_inlet_temperature_c - hot_out) - q,
        cold_side_energy_residual_w=cc * (cold_out - cold_inlet_temperature_c) - q,
        limiting_reason=reason,
    )
