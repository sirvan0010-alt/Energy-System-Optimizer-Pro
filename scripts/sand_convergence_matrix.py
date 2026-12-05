"""Multi-scenario spatial convergence matrix for the packed-bed solver.

This is a numerical grid-refinement study, not experimental validation. It
varies vessel scale, grain size and air mass flow over charge/discharge cycles.
The fine grid is a numerical reference only.
"""
from __future__ import annotations

import json
from dataclasses import replace
from math import sqrt

from eso.sand_battery import SandBedSpec, simulate_sand_bed


def interpolate(values: tuple[float, ...], position: float) -> float:
    coordinate = min(max(position * len(values) - 0.5, 0.0), len(values) - 1.0)
    left = int(coordinate)
    right = min(left + 1, len(values) - 1)
    fraction = coordinate - left
    return values[left] * (1.0 - fraction) + values[right] * fraction


def run_case(mass_kg: float, height_m: float, grain_m: float, flow_kg_s: float) -> dict:
    base = SandBedSpec(
        sand_mass_kg=mass_kg,
        bed_height_m=height_m,
        particle_diameter_m=grain_m,
        particle_sphericity=0.85,
        node_count=20,
        initial_temperature_c=100.0,
        maximum_solid_temperature_c=500.0,
        air_solid_heat_transfer_w_m2_k=50.0,
        wall_u_value_w_m2_k=0.0,
        maximum_pressure_drop_pa=None,
    )
    inlet = (450.0, 450.0, 20.0, 20.0)
    flows = (flow_kg_s,) * len(inlet)
    directions = (1, 1, -1, -1)
    node_counts = (20, 40, 80)
    runs = {
        count: simulate_sand_bed(
            inlet, flows, replace(base, node_count=count),
            timestep_hours=0.05, flow_direction=directions,
        )
        for count in node_counts
    }
    reference = runs[80]
    ref_profile = reference.final_solid_temperatures_c
    ref_outlet = tuple(row.air_outlet_temperature_c for row in reference.steps)
    rows = []
    for count in node_counts:
        result = runs[count]
        profile_errors = [
            abs(value - interpolate(ref_profile, (index + 0.5) / count))
            for index, value in enumerate(result.final_solid_temperatures_c)
        ]
        outlet_errors = [
            abs(a.air_outlet_temperature_c - b)
            for a, b in zip(result.steps, ref_outlet)
        ]
        rows.append({
            "node_count": count,
            "profile_max_abs_error_vs_80_c": max(profile_errors, default=0.0),
            "profile_rmse_vs_80_c": (
                sqrt(sum(value * value for value in profile_errors) / len(profile_errors))
                if profile_errors else 0.0
            ),
            "outlet_max_abs_error_vs_80_c": max(outlet_errors, default=0.0),
            "stored_energy_abs_error_vs_80_kwh": abs(
                result.steps[-1].stored_energy_kwh_th
                - reference.steps[-1].stored_energy_kwh_th
            ),
            "max_energy_residual_kwh": result.max_abs_energy_balance_residual_kwh,
            "all_steps_ok": all(step.status == "OK" for step in result.steps),
        })
    return {
        "geometry_mass_kg": mass_kg,
        "bed_height_m": height_m,
        "grain_diameter_m": grain_m,
        "air_mass_flow_kg_s": flow_kg_s,
        "cycle": "2 x charge at 450 C then 2 x discharge at 20 C",
        "duration_hours": 0.2,
        "reference": "80 nodes; numerical reference only",
        "results": rows,
    }


def main() -> None:
    cases = []
    for mass_kg, height_m in ((100.0, 1.0), (500.0, 2.0)):
        for grain_m in (0.0006, 0.0014, 0.0030):
            for flow_kg_s in (0.08, 0.12, 0.20):
                cases.append(run_case(mass_kg, height_m, grain_m, flow_kg_s))
    print(json.dumps({
        "study": "multi-geometry, grain-size and flow convergence matrix",
        "case_count": len(cases),
        "interpretation": (
            "Grid refinement only. It does not establish physical accuracy, "
            "correlation validity, material properties or experimental validation."
        ),
        "cases": cases,
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
