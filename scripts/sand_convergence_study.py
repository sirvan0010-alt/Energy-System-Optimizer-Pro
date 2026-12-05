"""Grid-refinement study for the packed-bed sand screening model.

Run with: python scripts/sand_convergence_study.py
The 400-node run is a numerical reference for this study only, not an
analytical solution or experimental truth. Results are emitted as JSON.
"""
from __future__ import annotations

import json
from dataclasses import replace
from math import isfinite

from eso.sand_battery import SandBedSpec, simulate_sand_bed


def thermocline_metrics(temperatures: tuple[float, ...], bed_height_m: float) -> tuple[float, float]:
    """Return 10–90% transition width and its axial centroid (screening metrics)."""
    low = min(temperatures)
    high = max(temperatures)
    span = high - low
    if span <= 1e-12:
        return 0.0, float("nan")
    lower = low + 0.1 * span
    upper = low + 0.9 * span
    dx = bed_height_m / len(temperatures)
    centers = [
        (index + 0.5) * dx
        for index, value in enumerate(temperatures)
        if lower <= value <= upper
    ]
    if not centers:
        return 0.0, float("nan")
    return len(centers) * dx, sum(centers) / len(centers)


def main() -> None:
    # Deliberately fixed scenario: compare spatial grids, not operating points.
    inlet = [450.0] * 12 + [20.0] * 12
    flow = [0.12] * 24
    direction = [1] * 12 + [-1] * 12
    base = SandBedSpec(
        sand_mass_kg=500.0,
        bed_height_m=2.0,
        particle_diameter_m=0.0014,
        particle_sphericity=1.0,
        node_count=20,
        initial_temperature_c=100.0,
        maximum_solid_temperature_c=500.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,  # isolate thermal grid error from fan screening
    )
    node_counts = (20, 40, 80, 160, 320, 400)
    runs = {}
    for count in node_counts:
        result = simulate_sand_bed(
            inlet,
            flow,
            replace(base, node_count=count),
            timestep_hours=1.0,
            flow_direction=direction,
        )
        runs[count] = result

    reference = runs[400]
    reference_outlet = [step.air_outlet_temperature_c for step in reference.steps]
    reference_energy = reference.steps[-1].stored_energy_kwh_th
    reference_width, reference_position = thermocline_metrics(
        reference.final_solid_temperatures_c, base.bed_height_m
    )
    rows = []
    for count in node_counts:
        result = runs[count]
        outlet = [step.air_outlet_temperature_c for step in result.steps]
        errors = [abs(a - b) for a, b in zip(outlet, reference_outlet)]
        final_energy = result.steps[-1].stored_energy_kwh_th
        width, position = thermocline_metrics(
            result.final_solid_temperatures_c, base.bed_height_m
        )
        rows.append({
            "node_count": count,
            "outlet_max_abs_error_vs_400_nodes_c": max(errors, default=0.0),
            "outlet_mean_abs_error_vs_400_nodes_c": (
                sum(errors) / len(errors) if errors else 0.0
            ),
            "final_stored_energy_kwh_th": final_energy,
            "final_energy_abs_error_vs_400_nodes_kwh": abs(
                final_energy - reference_energy
            ),
            "thermocline_10_90_width_m": width,
            "thermocline_width_abs_error_vs_400_nodes_m": abs(width - reference_width),
            "thermocline_centroid_m": position,
            "thermocline_centroid_abs_error_vs_400_nodes_m": (
                abs(position - reference_position)
                if isfinite(position) and isfinite(reference_position)
                else None
            ),
            "max_abs_energy_balance_residual_kwh": (
                result.max_abs_energy_balance_residual_kwh
            ),
            "all_steps_ok": all(step.status == "OK" for step in result.steps),
        })

    print(json.dumps({
        "scenario": {
            "description": "12 h charge at 450 C then 12 h discharge at 20 C",
            "mass_kg": base.sand_mass_kg,
            "bed_height_m": base.bed_height_m,
            "particle_diameter_m": base.particle_diameter_m,
            "mass_flow_kg_s": 0.12,
            "timestep_hours": 1.0,
        },
        "reference": (
            "400-node grid only; not an analytical or experimentally validated truth"
        ),
        "results": rows,
    }, indent=2))


if __name__ == "__main__":
    main()
