"""Integrated chronological dispatch, sizing search and automation concept."""
from dataclasses import dataclass
from itertools import product
from typing import Sequence
from .storage import BatterySpec
from .advanced_storage import HydrogenDispatchSpec

@dataclass(frozen=True)
class HybridSystemSpec:
    battery: BatterySpec
    hydrogen: HydrogenDispatchSpec|None=None
    sand_capacity_kwh_th: float=0
    sand_charge_kw_th: float=0
    sand_discharge_kw_th: float=0
    sand_loss_fraction_per_day: float=.01
    electric_heater_efficiency: float=.98
    grid_available: bool=True
    grid_import_limit_kw: float|None=None
    def validate(self):
        self.battery.validate()
        if min(self.sand_capacity_kwh_th,self.sand_charge_kw_th,self.sand_discharge_kw_th)<0: raise ValueError("Sand values must be >= 0")
        if not 0<=self.sand_loss_fraction_per_day<1 or not 0<self.electric_heater_efficiency<=1: raise ValueError("Invalid sand loss/heater efficiency")
        if self.grid_import_limit_kw is not None and self.grid_import_limit_kw<0: raise ValueError("Grid limit must be >= 0")
        if self.hydrogen: self.hydrogen.validate()

@dataclass(frozen=True)
class HybridHour:
    pv_kwh: float
    electric_load_kwh: float
    heat_load_kwh_th: float
    battery_soc: float
    battery_charge_kwh: float
    battery_discharge_kwh: float
    sand_soc: float
    sand_charge_kwh_th: float
    sand_delivered_kwh_th: float
    hydrogen_kg: float
    hydrogen_produced_kg: float
    hydrogen_electricity_kwh: float
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
@dataclass(frozen=True)
class HybridSimulation:
    hours: tuple[HybridHour,...]
    grid_import_kwh: float
    grid_export_kwh: float
    unmet_electricity_kwh: float
    unmet_heat_kwh_th: float
    renewable_used_kwh: float
    renewable_curtailed_kwh: float

def simulate_hybrid(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float], heat_load_kwh_th: Sequence[float], spec: HybridSystemSpec, *, timestep_hours=1, grid_available: Sequence[bool] | None = None):
    """PV-first dispatch; heat pump and direct thermal generator are not yet included."""
    spec.validate(); n=len(pv_kwh)
    if len(electric_load_kwh)!=n or len(heat_load_kwh_th)!=n or timestep_hours<=0: raise ValueError("Series lengths/timestep invalid")
    if grid_available is None: grid_available=[spec.grid_available]*n
    if len(grid_available)!=n: raise ValueError("grid_available must match the time series length")
    b=spec.battery; be=b.capacity_kwh*b.initial_soc; bmin=b.capacity_kwh*b.min_soc; bmax=b.capacity_kwh*b.max_soc
    sand=0.; h2=spec.hydrogen.initial_kg if spec.hydrogen else 0.; rows=[]
    imp=exp=ue=uh=used=curtailed=0.
    for i,(pv,load,heat,grid) in enumerate(zip(pv_kwh,electric_load_kwh,heat_load_kwh_th,grid_available)):
        pv,load,heat=float(pv),float(load),float(heat)
        if min(pv,load,heat)<0: raise ValueError(f"Negative input at {i}")
        surplus=max(0,pv-load); deficit=max(0,load-pv)
        charge=min(surplus,b.max_charge_kw*timestep_hours,max(0,bmax-be)/b.charge_efficiency); be+=charge*b.charge_efficiency; surplus-=charge
        discharge=min(deficit,b.max_discharge_kw*timestep_hours,max(0,be-bmin)*b.discharge_efficiency); be-=discharge/b.discharge_efficiency; deficit-=discharge
        hprod=hout=0.
        hs=spec.hydrogen
        if hs:
            h2-=h2*(1-(1-hs.leakage_fraction_per_day)**(timestep_hours/24))
            rate=hs.electrolyzer_efficiency_lhv/(hs.lhv_kwh_per_kg+hs.compression_kwh_per_kg)
            hprod=min(min(surplus,hs.electrolyzer_kw*timestep_hours)*rate,hs.tank_capacity_kg-h2)
            hin=hprod/rate if rate else 0; h2+=hprod; surplus-=hin
            kg=min(h2,deficit/(hs.lhv_kwh_per_kg*hs.fuel_cell_efficiency_lhv),hs.fuel_cell_kw*timestep_hours/(hs.lhv_kwh_per_kg*hs.fuel_cell_efficiency_lhv))
            hout=kg*hs.lhv_kwh_per_kg*hs.fuel_cell_efficiency_lhv; h2-=kg; deficit-=hout
        sand-=sand*(1-(1-spec.sand_loss_fraction_per_day)**(timestep_hours/24))
        from_sand=min(heat,spec.sand_discharge_kw_th*timestep_hours,sand); sand-=from_sand
        heat_left=heat-from_sand
        heater_in=min(surplus,spec.sand_charge_kw_th*timestep_hours/spec.electric_heater_efficiency,max(0,spec.sand_capacity_kwh_th-sand)/spec.electric_heater_efficiency)
        thermal_charge=heater_in*spec.electric_heater_efficiency; sand+=thermal_charge; surplus-=heater_in
        # Heat charged in this interval is available in this interval, but cannot exceed discharge rating.
        extra=min(heat_left,spec.sand_discharge_kw_th*timestep_hours,thermal_charge)
        sand-=extra; heat_delivered=from_sand+extra; heat_unmet=heat-heat_delivered
        if grid:
            grid_import=deficit if spec.grid_import_limit_kw is None else min(deficit,spec.grid_import_limit_kw*timestep_hours)
            unserved=max(0,deficit-grid_import); grid_export=surplus
        else:
            grid_import=0.; unserved=deficit; grid_export=0.; curtailed+=surplus
        imp+=grid_import; exp+=grid_export; ue+=unserved; uh+=heat_unmet
        used+=min(pv,load)+discharge+hout+heater_in
        rows.append(HybridHour(pv,load,heat,be/b.capacity_kwh,charge,discharge,
            sand/spec.sand_capacity_kwh_th if spec.sand_capacity_kwh_th else 0,thermal_charge,
            heat_delivered,h2,hprod,hout,grid_import,grid_export,unserved,heat_unmet))
    return HybridSimulation(tuple(rows),imp,exp,ue,uh,used,curtailed)

@dataclass(frozen=True)
class CostAssumptions:
    battery_eur_per_kwh: float=350
    hydrogen_tank_eur_per_kg: float=800
    electrolyzer_eur_per_kw: float=900
    fuel_cell_eur_per_kw: float=1500
    sand_eur_per_kwh_th: float=40
    unmet_electricity_penalty_eur_per_kwh: float=1000
    unmet_heat_penalty_eur_per_kwh: float=250

def optimize_storage_sizes(pv_kwh: Sequence[float], electric_load_kwh: Sequence[float], heat_load_kwh_th: Sequence[float], *, battery_capacities_kwh: Sequence[float], sand_capacities_kwh_th: Sequence[float], hydrogen_capacities_kg: Sequence[float], battery_power_ratio=.5, costs=CostAssumptions()):
    """Finite grid search, not a global or lifecycle-cost optimizer."""
    ranked=[]
    for batt,sand,h2 in product(battery_capacities_kwh,sand_capacities_kwh_th,hydrogen_capacities_kg):
        if batt<=0: continue
        bs=BatterySpec(batt,batt*battery_power_ratio,batt*battery_power_ratio,initial_soc=.5)
        hs=HydrogenDispatchSpec(h2*.5,h2*.25,h2) if h2 else None
        sim=simulate_hybrid(pv_kwh,electric_load_kwh,heat_load_kwh_th,HybridSystemSpec(bs,hs,sand,sand,sand))
        capex=batt*costs.battery_eur_per_kwh+sand*costs.sand_eur_per_kwh_th
        if hs: capex+=h2*costs.hydrogen_tank_eur_per_kg+hs.electrolyzer_kw*costs.electrolyzer_eur_per_kw+hs.fuel_cell_kw*costs.fuel_cell_eur_per_kw
        score=capex+sim.unmet_electricity_kwh*costs.unmet_electricity_penalty_eur_per_kwh+sim.unmet_heat_kwh_th*costs.unmet_heat_penalty_eur_per_kwh
        ranked.append(dict(battery_kwh=batt,sand_kwh_th=sand,hydrogen_kg=h2,estimated_capex_eur=capex,unmet_electricity_kwh=sim.unmet_electricity_kwh,unmet_heat_kwh_th=sim.unmet_heat_kwh_th,objective_score_eur=score))
    return sorted(ranked,key=lambda x:x["objective_score_eur"])

def automation_concept():
    return {"controller_options":["Home Assistant","Loxone","Siemens LOGO!/S7","Modbus/MQTT EMS"],
      "inputs":["PV_power_kW","house_load_kW","battery_SOC_pct","grid_available","sand_temperature_C","hydrogen_level_kg","heat_demand_kW_th"],
      "outputs":["battery_charge_limit_kW","battery_discharge_limit_kW","sand_heater_power_limit_kW","electrolyzer_power_setpoint_kW","fuel_cell_power_setpoint_kW","EV_charge_limit_kW","noncritical_load_shed_request"],
      "interlocks":["BMS protections remain autonomous and certified","Hydrogen pressure/leak/fire protections are hardwired and certified","Thermal overtemperature cut-out is independent","Grid anti-islanding remains certified"],
      "fallback":"On communications loss, devices return to manufacturer-approved local safe mode."}
