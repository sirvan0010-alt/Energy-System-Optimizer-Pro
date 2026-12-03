"""Small reproducible example of the experimental hybrid storage API.

Run from the repository root with: python examples/storage_comparison.py
"""
from eso.storage import BatterySpec
from eso.advanced_storage import HydrogenDispatchSpec, size_sand_geometry, battery_spec_for_chemistry
from eso.system import HybridSystemSpec, simulate_hybrid, optimize_storage_sizes

# Two days represented by eight 6-hour steps. Replace these with real profiles.
pv_kwh = [0, 4, 12, 8, 0, 0, 0, 0]
electric_load_kwh = [2, 2, 2, 2, 3, 3, 3, 3]
heat_load_kwh_th = [3, 2, 1, 0, 3, 3, 2, 2]

battery = battery_spec_for_chemistry(12, 5, 5, "LFP")
hydrogen = HydrogenDispatchSpec(electrolyzer_kw=3, fuel_cell_kw=2, tank_capacity_kg=2)
sand = size_sand_geometry(12, cylinder_height_m=2)
spec = HybridSystemSpec(
    battery=battery,
    hydrogen=hydrogen,
    sand_capacity_kwh_th=sand.ideal_capacity_kwh_th,
    sand_charge_kw_th=4,
    sand_discharge_kw_th=4,
    grid_available=False,
)
result = simulate_hybrid(pv_kwh, electric_load_kwh, heat_load_kwh_th, spec)
print("Integrated scenario")
print(f"Sand mass: {sand.mass_kg:.0f} kg; volume: {sand.volume_m3:.2f} m3")
print(f"Unserved electricity: {result.unmet_electricity_kwh:.2f} kWh")
print(f"Unserved heat: {result.unmet_heat_kwh_th:.2f} kWh_th")
print(f"Curtailed PV: {result.renewable_curtailed_kwh:.2f} kWh")

ranked = optimize_storage_sizes(
    pv_kwh, electric_load_kwh, heat_load_kwh_th,
    battery_capacities_kwh=[6, 12, 18],
    sand_capacities_kwh_th=[0, 6, 12, 18],
    hydrogen_capacities_kg=[0, 1, 2],
)
print("Top candidate:", ranked[0] if ranked else "No valid candidates")
