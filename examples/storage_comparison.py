"""Runnable example of the experimental hybrid thermal/electrical storage API."""
from eso.advanced_storage import size_sand_geometry, size_water_tank, battery_spec_for_chemistry
from eso.system import HybridSystemSpec, simulate_hybrid, optimize_storage_sizes

# Eight consecutive hourly steps. Replace these illustrative profiles with measured data.
pv_kwh = [0, 4, 12, 8, 0, 0, 0, 0]
electric_load_kwh = [2, 2, 2, 2, 3, 3, 3, 3]
heat_load_kwh_th = [3, 2, 1, 0, 3, 3, 2, 2]

battery = battery_spec_for_chemistry(12, 5, 5, "LFP")
sand = size_sand_geometry(12, cylinder_height_m=2)
water = size_water_tank(8, usable_delta_temperature_k=40)
spec = HybridSystemSpec(
    battery=battery,
    sand_capacity_kwh_th=sand.ideal_capacity_kwh_th,
    sand_charge_kw_th=4,
    sand_discharge_kw_th=4,
    water_capacity_kwh_th=water.capacity_kwh_th,
    water_charge_kw_th=4,
    water_discharge_kw_th=4,
    grid_available=False,
)
result = simulate_hybrid(pv_kwh, electric_load_kwh, heat_load_kwh_th, spec)
print("Integrated scenario")
print(f"Sand mass: {sand.mass_kg:.0f} kg; volume: {sand.volume_m3:.2f} m3")
print(f"Water tank: {water.volume_litres:.0f} l; thermal capacity: {water.capacity_kwh_th:.1f} kWh_th")
print(f"Unserved electricity: {result.unmet_electricity_kwh:.2f} kWh")
print(f"Unserved heat: {result.unmet_heat_kwh_th:.2f} kWh_th")
print(f"Curtailed PV: {result.renewable_curtailed_kwh:.2f} kWh")

ranked = optimize_storage_sizes(
    pv_kwh, electric_load_kwh, heat_load_kwh_th,
    battery_capacities_kwh=[6, 12, 18],
    sand_capacities_kwh_th=[0, 6, 12, 18],
    water_capacities_kwh_th=[0, 4, 8, 12],
)
print("Top candidate:", ranked[0] if ranked else "No valid candidates")
