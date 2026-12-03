import pytest
from eso.advanced_storage import chemistry_preset, HydrogenDispatchSpec, SandGeometry, simulate_hydrogen, size_sand_geometry
from eso.storage import BatterySpec
from eso.system import HybridSystemSpec, automation_concept, optimize_storage_sizes, simulate_hybrid

def test_chemistry_presets():
    assert chemistry_preset("LFP").max_soc > chemistry_preset("NMC").max_soc
    assert "construction" in chemistry_preset("LI_POLYMER").note

def test_sand_geometry():
    sized=size_sand_geometry(100,cylinder_height_m=2)
    assert sized.ideal_capacity_kwh_th==pytest.approx(100)
    geom=SandGeometry(sized.mass_kg,1600,.84,500,sized.cylinder_diameter_m,2,.2,20,400)
    geom.validate()
    assert geom.estimated_standing_loss_kw>0

def test_hydrogen_chronological():
    result=simulate_hydrogen([10,0],[0,2],HydrogenDispatchSpec(10,2,5))
    assert result.total_produced_kg>0
    assert result.total_fuel_cell_output_kwh==pytest.approx(2)
    assert result.final_kg<result.total_produced_kg

def test_hybrid_dispatch():
    spec=HybridSystemSpec(BatterySpec(4,2,2,initial_soc=.5),sand_capacity_kwh_th=3,sand_charge_kw_th=2,sand_discharge_kw_th=2,grid_available=False)
    result=simulate_hybrid([4,0],[1,3],[0,1],spec)
    assert result.unmet_electricity_kwh>=0 and result.unmet_heat_kwh_th>=0
    assert len(result.hours)==2
    mixed=simulate_hybrid([4,0],[1,3],[0,1],spec,grid_available=[True,False])
    assert mixed.unmet_electricity_kwh>0

def test_grid_search_and_automation():
    result=optimize_storage_sizes([4,0],[1,2],[0,1],battery_capacities_kwh=[2,4],sand_capacities_kwh_th=[0,2],hydrogen_capacities_kg=[0])
    assert result[0]["objective_score_eur"]<=result[-1]["objective_score_eur"]
    assert "BMS protections remain autonomous and certified" in automation_concept()["interlocks"]


def test_chemistry_factory_and_life_estimate():
    from eso.advanced_storage import battery_spec_for_chemistry, estimate_battery_life_years
    spec = battery_spec_for_chemistry(10, 5, 5, "LFP")
    assert spec.chemistry == "LFP"
    assert spec.min_soc == pytest.approx(.10)
    assert estimate_battery_life_years(1000, 10, "LFP") <= 15
