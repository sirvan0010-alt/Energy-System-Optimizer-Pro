"""Grid-refinement study for the packed-bed sand screening model.

Run with: python scripts/sand_convergence_study.py
The 2000-node spatial grid and 0.03125 h temporal step are numerical references
for refinement studies only, not analytical solutions or experimental truth.
Results are emitted as JSON.
"""
from __future__ import annotations

import json
from dataclasses import replace
from itertools import pairwise
from math import sqrt

from eso.sand_battery import SandBedSpec, simulate_sand_bed


def interpolate(values: tuple[float, ...], position: float) -> float:
    """Linearly interpolate cell-centred values at a normalised [0, 1] position."""
    if len(values) == 1:
        return values[0]
    coordinate = position * len(values) - 0.5
    coordinate = min(max(coordinate, 0.0), len(values) - 1.0)
    left = int(coordinate)
    right = min(left + 1, len(values) - 1)
    fraction = coordinate - left
    return values[left] * (1.0 - fraction) + values[right] * fraction


def threshold_position(
    values: tuple[float, ...], threshold: float
) -> float | None:
    """Find first threshold crossing on a linearly interpolated cell-centre profile."""
    if len(values) < 2:
        return None
    for index, (left, right) in enumerate(pairwise(values)):
        if (left - threshold) * (right - threshold) <= 0 and left != right:
            fraction = (threshold - left) / (right - left)
            return (index + 0.5 + fraction) / len(values)
    return None


def thermocline_metrics(
    temperatures: tuple[float, ...]
) -> tuple[float | None, float | None]:
    """Return interpolated 10–90% width and midpoint, normalised by bed height."""
    low, high = min(temperatures), max(temperatures)
    if high - low <= 1e-12:
        return None, None
    p10 = threshold_position(temperatures, low + 0.1 * (high - low))
    p90 = threshold_position(temperatures, low + 0.9 * (high - low))
    if p10 is None or p90 is None:
        return None, None
    return abs(p90 - p10), (p90 + p10) / 2.0


def main() -> None:
    # A half-hour charge window keeps the reference bed away from full saturation.
    inlet = [450.0] * 2
    flow = [0.12] * 2
    timestep_hours = 0.25
    base = SandBedSpec(
        sand_mass_kg=500.0,
        bed_height_m=2.0,
        particle_diameter_m=0.0014,
        particle_sphericity=1.0,
        node_count=20,
        initial_temperature_c=100.0,
        maximum_solid_temperature_c=500.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
    )
    node_counts = (20, 40, 80, 160, 320, 400, 500, 800, 1000, 1500, 2000)
    runs = {}
    for count in node_counts:
        runs[count] = simulate_sand_bed(
            inlet,
            flow,
            replace(base, node_count=count),
            timestep_hours=timestep_hours,
        )

    reference = runs[2000]
    reference_outlet = tuple(
        step.air_outlet_temperature_c for step in reference.steps
    )
    reference_profile = reference.final_solid_temperatures_c
    reference_energy = reference.steps[-1].stored_energy_kwh_th
    reference_width, reference_position = thermocline_metrics(reference_profile)
    maximum_capacity = (
        base.sand_mass_kg
        * base.specific_heat_kj_kg_k
        * (base.maximum_solid_temperature_c - base.ambient_temperature_c)
        / 3600.0
    )
    if reference_width is None or reference_position is None:
        raise RuntimeError("Reference case does not contain a measurable thermocline")
    if reference_energy >= 0.8 * maximum_capacity:
        raise RuntimeError(
            "Reference case is too close to full saturation for a useful grid study"
        )
    if max(reference_profile) - min(reference_profile) < 20.0:
        raise RuntimeError("Reference temperature profile is too close to uniform")

    rows = []
    for count in node_counts:
        result = runs[count]
        outlet = tuple(step.air_outlet_temperature_c for step in result.steps)
        outlet_errors = [abs(a - b) for a, b in zip(outlet, reference_outlet)]
        profile_errors = [
            abs(value - interpolate(reference_profile, (index + 0.5) / count))
            for index, value in enumerate(result.final_solid_temperatures_c)
        ]
        final_energy = result.steps[-1].stored_energy_kwh_th
        width, position = thermocline_metrics(result.final_solid_temperatures_c)
        rows.append({
            "node_count": count,
            "outlet_max_abs_error_vs_2000_nodes_c": max(outlet_errors, default=0.0),
            "outlet_mean_abs_error_vs_2000_nodes_c": (
                sum(outlet_errors) / len(outlet_errors) if outlet_errors else 0.0
            ),
            "final_stored_energy_kwh_th": final_energy,
            "final_energy_abs_error_vs_2000_nodes_kwh": abs(
                final_energy - reference_energy
            ),
            "final_profile_max_abs_error_vs_2000_nodes_c": max(
                profile_errors, default=0.0
            ),
            "final_profile_rmse_vs_2000_nodes_c": (
                sqrt(sum(error * error for error in profile_errors) / len(profile_errors))
                if profile_errors else 0.0
            ),
            "thermocline_10_90_width_fraction": width,
            "thermocline_width_abs_error_fraction_vs_2000_nodes": (
                abs(width - reference_width)
                if width is not None and reference_width is not None else None
            ),
            "thermocline_centroid_fraction": position,
            "thermocline_centroid_abs_error_vs_2000_nodes": (
                abs(position - reference_position)
                if position is not None and reference_position is not None else None
            ),
            "max_abs_energy_balance_residual_kwh": (
                result.max_abs_energy_balance_residual_kwh
            ),
            "all_steps_ok": all(step.status == "OK" for step in result.steps),
        })

    print(json.dumps({
        "scenario": {
            "description": "0.5 h charge-only snapshot at 450 C inlet",
            "mass_kg": base.sand_mass_kg,
            "bed_height_m": base.bed_height_m,
            "particle_diameter_m": base.particle_diameter_m,
            "mass_flow_kg_s": 0.12,
            "duration_hours": len(inlet) * timestep_hours,
            "timestep_hours": timestep_hours,
        },
        "reference": (
            "2000-node grid only; not an analytical or experimentally validated truth"
        ),
        "results": rows,
    }, indent=2, allow_nan=False))

    # Temporal refinement at a fixed 1000-node grid. All runs cover the same
    # 0.5 h physical interval; the 0.03125 h run is a numerical reference only.
    temporal_base = replace(base, node_count=1000)
    duration_hours = 0.5
    timestep_values = (0.25, 0.125, 0.0625, 0.03125)
    temporal_runs = {}
    for step_hours in timestep_values:
        step_count = round(duration_hours / step_hours)
        temporal_runs[step_hours] = simulate_sand_bed(
            [450.0] * step_count,
            [0.12] * step_count,
            temporal_base,
            timestep_hours=step_hours,
        )
    temporal_reference = temporal_runs[0.03125]
    temporal_reference_profile = temporal_reference.final_solid_temperatures_c
    temporal_reference_energy = temporal_reference.steps[-1].stored_energy_kwh_th
    temporal_reference_outlet = temporal_reference.steps[-1].air_outlet_temperature_c
    temporal_rows = []
    for step_hours in timestep_values:
        result = temporal_runs[step_hours]
        profile_errors = [
            abs(value - reference_value)
            for value, reference_value in zip(
                result.final_solid_temperatures_c,
                temporal_reference_profile,
            )
        ]
        final_step = result.steps[-1]
        temporal_rows.append({
            "timestep_hours": step_hours,
            "step_count": len(result.steps),
            "final_outlet_abs_error_vs_0_03125h_c": abs(
                final_step.air_outlet_temperature_c - temporal_reference_outlet
            ),
            "final_energy_abs_error_vs_0_03125h_kwh": abs(
                final_step.stored_energy_kwh_th - temporal_reference_energy
            ),
            "final_profile_max_abs_error_vs_0_03125h_c": max(
                profile_errors, default=0.0
            ),
            "final_profile_rmse_vs_0_03125h_c": (
                sqrt(sum(error * error for error in profile_errors) / len(profile_errors))
                if profile_errors else 0.0
            ),
            "max_abs_energy_balance_residual_kwh": (
                result.max_abs_energy_balance_residual_kwh
            ),
            "all_steps_ok": all(step.status == "OK" for step in result.steps),
        })

    print(json.dumps({
        "temporal_study": {
            "description": "0.5 h charge-only run at fixed 1000 nodes",
            "node_count": temporal_base.node_count,
            "duration_hours": duration_hours,
            "reference_timestep_hours": 0.03125,
            "results": temporal_rows,
        }
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
