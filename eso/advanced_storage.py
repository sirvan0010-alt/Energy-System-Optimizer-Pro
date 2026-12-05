"""Extended storage models: battery chemistry, sand and hot-water thermal storage."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, pi

from .contracts import energy_balance_residual_kwh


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
        positive = (
            "mass_kg", "density_kg_m3", "specific_heat_kj_kg_k",
            "usable_delta_temperature_k", "cylinder_diameter_m", "cylinder_height_m",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in (
            "insulation_u_value_w_m2_k", "ambient_temperature_c",
            "mean_storage_temperature_c",
        ):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if (
            self.insulation_u_value_w_m2_k < 0
            or self.mean_storage_temperature_c < self.ambient_temperature_c
        ):
            raise ValueError("Invalid insulation or temperature")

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


@dataclass(frozen=True)
class WaterTankSizing:
    volume_litres: float
    usable_delta_temperature_k: float
    capacity_kwh_th: float
    water_mass_kg: float


def size_water_tank(required_kwh_th: float, *, usable_delta_temperature_k: float = 40.0,
                    water_density_kg_m3: float = 1000.0,
                    specific_heat_kj_kg_k: float = 4.186) -> WaterTankSizing:
    """Size usable hot-water volume from sensible heat capacity."""
    vals=(required_kwh_th,usable_delta_temperature_k,water_density_kg_m3,specific_heat_kj_kg_k)
    if any(not isfinite(x) or x < 0 for x in vals) or any(x == 0 for x in vals[1:]):
        raise ValueError("Invalid water tank sizing input")
    mass=required_kwh_th*3600/(specific_heat_kj_kg_k*usable_delta_temperature_k)
    return WaterTankSizing(mass/water_density_kg_m3*1000,usable_delta_temperature_k,required_kwh_th,mass)


@dataclass(frozen=True)
class WaterTank:
    volume_litres: float
    minimum_temperature_c: float = 35.0
    maximum_temperature_c: float = 75.0
    ambient_temperature_c: float = 20.0
    standing_loss_w_per_k: float = 2.0
    heater_power_kw: float = 6.0
    heat_exchanger_power_kw: float = 6.0
    initial_temperature_c: float = 35.0
    water_density_kg_m3: float = 1000.0
    specific_heat_kj_kg_k: float = 4.186

    def validate(self):
        positive = ("volume_litres", "water_density_kg_m3", "specific_heat_kj_kg_k")
        nonnegative = (
            "standing_loss_w_per_k", "heater_power_kw", "heat_exchanger_power_kw",
        )
        temperatures = (
            "minimum_temperature_c", "maximum_temperature_c",
            "ambient_temperature_c", "initial_temperature_c",
        )
        for name in positive:
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in nonnegative:
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        for name in temperatures:
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if not self.minimum_temperature_c < self.maximum_temperature_c:
            raise ValueError("minimum_temperature_c must be below maximum_temperature_c")
        if not self.minimum_temperature_c <= self.initial_temperature_c <= self.maximum_temperature_c:
            raise ValueError("initial_temperature_c must be within operating range")

    @property
    def water_mass_kg(self):
        return self.volume_litres/1000*self.water_density_kg_m3

    @property
    def usable_capacity_kwh_th(self):
        return self.water_mass_kg*self.specific_heat_kj_kg_k*(self.maximum_temperature_c-self.minimum_temperature_c)/3600

    @property
    def heat_loss_kw_at_max_temperature(self):
        return self.standing_loss_w_per_k*max(0,self.maximum_temperature_c-self.ambient_temperature_c)/1000


@dataclass(frozen=True)
class WaterTankHour:
    temperature_c: float
    stored_energy_kwh_th: float
    charged_kwh_th: float
    delivered_kwh_th: float
    standing_loss_kwh_th: float
    unmet_heat_kwh_th: float
    storage_balance_residual_kwh: float


@dataclass(frozen=True)
class WaterTankSimulation:
    hours: tuple[WaterTankHour,...]
    final_temperature_c: float
    total_charged_kwh_th: float
    total_delivered_kwh_th: float
    total_losses_kwh_th: float
    total_unmet_heat_kwh_th: float
    max_abs_storage_balance_residual_kwh: float


def simulate_water_tank(charge_power_kw: Sequence[float], heat_demand_kwh_th: Sequence[float],
                        tank: WaterTank, *, timestep_hours: float = 1.0) -> WaterTankSimulation:
    """Chronological single-node tank model; charge_power_kw is thermal input power."""
    tank.validate()
    if (
        len(charge_power_kw) != len(heat_demand_kwh_th)
        or not isfinite(timestep_hours)
        or timestep_hours <= 0
    ):
        raise ValueError("Series lengths must match and timestep must be finite and positive")
    mass=tank.water_mass_kg
    capacity_kj_k=mass*tank.specific_heat_kj_kg_k
    stored=(tank.initial_temperature_c-tank.minimum_temperature_c)*capacity_kj_k/3600
    max_energy=tank.usable_capacity_kwh_th
    rows=[]
    for i,(power,demand) in enumerate(zip(charge_power_kw,heat_demand_kwh_th)):
        stored_before=stored
        if not isfinite(power) or not isfinite(demand) or power < 0 or demand < 0:
            raise ValueError(f"Invalid tank input at timestep {i}")
        temperature=tank.minimum_temperature_c+stored*3600/capacity_kj_k
        potential_loss=tank.standing_loss_w_per_k*max(0,temperature-tank.ambient_temperature_c)*timestep_hours/1000
        loss=min(stored,potential_loss)
        stored-=loss
        charged=min(power,tank.heater_power_kw)*timestep_hours
        charged=min(charged,max(0,max_energy-stored))
        stored+=charged
        delivered=min(demand,tank.heat_exchanger_power_kw*timestep_hours,stored)
        stored-=delivered
        unmet=demand-delivered
        temperature=tank.minimum_temperature_c+stored*3600/capacity_kj_k
        balance_residual=energy_balance_residual_kwh(
            charged,delivered,stored-stored_before,loss
        )
        rows.append(WaterTankHour(temperature,stored,charged,delivered,loss,unmet,balance_residual))
    return WaterTankSimulation(tuple(rows),rows[-1].temperature_c if rows else tank.initial_temperature_c,
        sum(x.charged_kwh_th for x in rows),sum(x.delivered_kwh_th for x in rows),
        sum(x.standing_loss_kwh_th for x in rows),sum(x.unmet_heat_kwh_th for x in rows),
        max((abs(x.storage_balance_residual_kwh) for x in rows),default=0.0))
