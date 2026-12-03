"""Extended storage models: chemistry presets, sand geometry and H2 dispatch."""
from dataclasses import dataclass
from math import isfinite, pi
from typing import Sequence

@dataclass(frozen=True)
class ChemistryPreset:
    name: str
    round_trip_efficiency: float
    min_soc: float
    max_soc: float
    indicative_cycle_life: int
    indicative_calendar_life_years: float
    note: str

CHEMISTRY_PRESETS = {
 "LFP": ChemistryPreset("LFP", .94, .10, .95, 6000, 15, "Illustrative stationary LFP values; replace with product data."),
 "NMC": ChemistryPreset("NMC", .93, .10, .90, 3000, 12, "Illustrative NMC values; product and operating window dominate."),
 "LI_POLYMER": ChemistryPreset("Li-polymer", .92, .10, .90, 1500, 8, "Polymer is cell construction, not a unique chemistry."),
}
def chemistry_preset(name: str) -> ChemistryPreset:
    key=name.upper().replace("-","_")
    if key not in CHEMISTRY_PRESETS: raise ValueError(f"Unknown chemistry: {name}")
    return CHEMISTRY_PRESETS[key]

@dataclass(frozen=True)
class SandGeometry:
    mass_kg: float
    density_kg_m3: float
    specific_heat_kj_kg_k: float
    usable_delta_temperature_k: float
    cylinder_diameter_m: float
    cylinder_height_m: float
    insulation_u_value_w_m2_k: float
    ambient_temperature_c: float
    mean_storage_temperature_c: float
    @property
    def volume_m3(self): return self.mass_kg/self.density_kg_m3
    @property
    def thermal_capacity_kwh(self): return self.mass_kg*self.specific_heat_kj_kg_k*self.usable_delta_temperature_k/3600
    @property
    def external_area_m2(self):
        r=self.cylinder_diameter_m/2
        return 2*pi*r*self.cylinder_height_m+2*pi*r*r
    @property
    def estimated_standing_loss_kw(self):
        return self.insulation_u_value_w_m2_k*self.external_area_m2*max(0,self.mean_storage_temperature_c-self.ambient_temperature_c)/1000
    def validate(self):
        for n in ("mass_kg","density_kg_m3","specific_heat_kj_kg_k","usable_delta_temperature_k","cylinder_diameter_m","cylinder_height_m"):
            v=getattr(self,n)
            if not isfinite(v) or v<=0: raise ValueError(f"{n} must be finite and > 0")
        if self.insulation_u_value_w_m2_k<0 or self.mean_storage_temperature_c<self.ambient_temperature_c: raise ValueError("Invalid insulation or temperature")

@dataclass(frozen=True)
class SandSizingResult:
    mass_kg: float
    volume_m3: float
    cylinder_diameter_m: float
    cylinder_height_m: float
    ideal_capacity_kwh_th: float

def size_sand_geometry(required_kwh_th: float, *, density_kg_m3=1600, specific_heat_kj_kg_k=.84, delta_temperature_k=500, cylinder_height_m=3):
    vals=(required_kwh_th,density_kg_m3,specific_heat_kj_kg_k,delta_temperature_k,cylinder_height_m)
    if any(not isfinite(x) or x<0 for x in vals) or any(x==0 for x in vals[1:]): raise ValueError("Invalid sand sizing input")
    mass=required_kwh_th*3600/(specific_heat_kj_kg_k*delta_temperature_k)
    volume=mass/density_kg_m3
    diameter=(4*volume/(pi*cylinder_height_m))**.5 if volume else 0
    return SandSizingResult(mass,volume,diameter,cylinder_height_m,required_kwh_th)

@dataclass(frozen=True)
class HydrogenDispatchSpec:
    electrolyzer_kw: float
    fuel_cell_kw: float
    tank_capacity_kg: float
    electrolyzer_efficiency_lhv: float=.68
    fuel_cell_efficiency_lhv: float=.52
    lhv_kwh_per_kg: float=33.33
    compression_kwh_per_kg: float=1.5
    leakage_fraction_per_day: float=.0005
    initial_kg: float=0
    def validate(self):
        for n in ("electrolyzer_kw","fuel_cell_kw","tank_capacity_kg","compression_kwh_per_kg","initial_kg"):
            if not isfinite(getattr(self,n)) or getattr(self,n)<0: raise ValueError(f"Invalid {n}")
        if self.lhv_kwh_per_kg<=0 or not 0<self.electrolyzer_efficiency_lhv<=1 or not 0<self.fuel_cell_efficiency_lhv<=1: raise ValueError("Invalid H2 efficiency/LHV")
        if not 0<=self.leakage_fraction_per_day<1 or self.initial_kg>self.tank_capacity_kg: raise ValueError("Invalid H2 leakage or initial mass")

@dataclass(frozen=True)
class HydrogenHour:
    stored_kg: float
    electrolyzer_input_kwh: float
    hydrogen_produced_kg: float
    fuel_cell_output_kwh: float
    hydrogen_consumed_kg: float
    leakage_kg: float
    unmet_electricity_kwh: float
@dataclass(frozen=True)
class HydrogenSimulation:
    hours: tuple[HydrogenHour,...]
    final_kg: float
    total_produced_kg: float
    total_consumed_kg: float
    total_fuel_cell_output_kwh: float
    total_unmet_electricity_kwh: float

def simulate_hydrogen(surplus_electricity_kwh: Sequence[float], electric_demand_kwh: Sequence[float], spec: HydrogenDispatchSpec, *, timestep_hours=1):
    spec.validate()
    if len(surplus_electricity_kwh)!=len(electric_demand_kwh) or timestep_hours<=0: raise ValueError("Invalid series or timestep")
    stored=spec.initial_kg; rows=[]
    for i,(surplus,demand) in enumerate(zip(surplus_electricity_kwh,electric_demand_kwh)):
        if not isfinite(surplus) or not isfinite(demand) or min(surplus,demand)<0: raise ValueError(f"Invalid input at {i}")
        leak=stored*(1-(1-spec.leakage_fraction_per_day)**(timestep_hours/24)); stored-=leak
        kg_per_kwh=spec.electrolyzer_efficiency_lhv/(spec.lhv_kwh_per_kg+spec.compression_kwh_per_kg)
        produced=min(min(surplus,spec.electrolyzer_kw*timestep_hours)*kg_per_kwh,spec.tank_capacity_kg-stored)
        input_used=produced/kg_per_kwh if kg_per_kwh else 0
        kg_need=demand/(spec.lhv_kwh_per_kg*spec.fuel_cell_efficiency_lhv)
        consumed=min(stored,kg_need,spec.fuel_cell_kw*timestep_hours/(spec.lhv_kwh_per_kg*spec.fuel_cell_efficiency_lhv))
        output=consumed*spec.lhv_kwh_per_kg*spec.fuel_cell_efficiency_lhv; stored-=consumed
        stored+=produced  # Produced hydrogen enters inventory after this timestep's dispatch.
        rows.append(HydrogenHour(stored,input_used,produced,output,consumed,leak,max(0,demand-output)))
    return HydrogenSimulation(tuple(rows),stored,sum(x.hydrogen_produced_kg for x in rows),sum(x.hydrogen_consumed_kg for x in rows),sum(x.fuel_cell_output_kwh for x in rows),sum(x.unmet_electricity_kwh for x in rows))


def battery_spec_for_chemistry(capacity_kwh: float, max_charge_kw: float,
                               max_discharge_kw: float, chemistry: str,
                               *, initial_soc: float = 0.5):
    """Build the common dispatch spec from an explicitly illustrative chemistry preset."""
    from math import sqrt
    from .storage import BatterySpec
    preset = chemistry_preset(chemistry)
    one_way = sqrt(preset.round_trip_efficiency)
    return BatterySpec(
        capacity_kwh=capacity_kwh,
        max_charge_kw=max_charge_kw,
        max_discharge_kw=max_discharge_kw,
        charge_efficiency=one_way,
        discharge_efficiency=one_way,
        min_soc=preset.min_soc,
        max_soc=preset.max_soc,
        initial_soc=initial_soc,
        chemistry=preset.name,
    )


def estimate_battery_life_years(annual_discharge_kwh: float,
                                nominal_capacity_kwh: float,
                                chemistry: str) -> float:
    """Screening life estimate from equivalent full cycles and calendar-life cap.

    Assumes annual discharged energy is measured at the battery DC side and
    ignores temperature, C-rate, depth-of-discharge distribution and ageing
    acceleration. It is not a warranty prediction.
    """
    if not isfinite(annual_discharge_kwh) or annual_discharge_kwh < 0:
        raise ValueError("annual_discharge_kwh must be finite and >= 0")
    if not isfinite(nominal_capacity_kwh) or nominal_capacity_kwh <= 0:
        raise ValueError("nominal_capacity_kwh must be finite and > 0")
    preset = chemistry_preset(chemistry)
    if annual_discharge_kwh == 0:
        return preset.indicative_calendar_life_years
    equivalent_full_cycles_per_year = annual_discharge_kwh / nominal_capacity_kwh
    cycle_life_years = preset.indicative_cycle_life / equivalent_full_cycles_per_year
    return min(cycle_life_years, preset.indicative_calendar_life_years)
