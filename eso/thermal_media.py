"""Multi-material catalogue and sizing/economic helpers for packed-bed TES.

Built-in properties are literature screening values near a reference temperature,
not supplier guarantees. Material identity and particle grading are independent.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, isfinite, pi

from .sand_battery import SandBedSpec


@dataclass(frozen=True)
class ThermalMedium:
    key: str
    name_cs: str
    category: str
    particle_density_kg_m3: float
    specific_heat_kj_kg_k: float
    conductivity_w_m_k: float
    reference_temperature_c: float
    source: str
    caveat_cs: str


THERMAL_MEDIA = {
    "quartz_silica": ThermalMedium("quartz_silica", "Křemičitý písek / křemen", "sand", 2650, 0.837, 1.402, 25, "NREL report 84728", "cp se mění s teplotou; alfa-beta přeměna křemene je poblíž 573 °C."),
    "quartzite": ThermalMedium("quartzite", "Křemenec", "rock", 2576, 0.8183, 5.2, 25, "Energies 2024, 17(14), 3544", "Ověřit mineralogii, pórovitost, vlhkost a tepelný šok."),
    "basalt": ThermalMedium("basalt", "Čedič (bazalt)", "rock", 2768, 0.8521, 2.1, 25, "Energies 2024, 17(14), 3544", "Vlastnosti závisejí na ložisku a mineralogii."),
    "granite": ThermalMedium("granite", "Žula", "rock", 2642.8, 0.8597, 3.0, 25, "Energies 2024, 17(14), 3544", "Ověřit mineralogii, vlhkost a praskání při cyklování."),
    "sandstone": ThermalMedium("sandstone", "Pískovec", "rock", 2481.5, 0.7745, 2.7, 25, "Energies 2024, 17(14), 3544", "Pórovitost a vlhkost zásadně ovlivňují chování."),
    "limestone": ThermalMedium("limestone", "Vápenec", "rock", 2600, 0.810, 2.2, 25, "Energies 2024, 17(14), 3544", "Při vysokých teplotách mohou probíhat chemické změny."),
    "alumina": ThermalMedium("alumina", "Oxid hlinitý (korundová keramika)", "ceramic", 3984, 0.7586, 33.4, 25, "Energies 2024, 17(14), 3544", "Hodnota závisí na čistotě a pórovitosti; průmyslová keramika bývá dražší."),
    "castable_ceramic": ThermalMedium("castable_ceramic", "Litá žáruvzdorná keramika", "ceramic", 3500, 0.866, 1.4, 25, "Energies 2024, 17(14), 3544", "Složení pojiva a vysoušení jsou rozhodující."),
    "magnetite": ThermalMedium("magnetite", "Magnetit", "mineral", 4890, 0.745, 5.6, 100, "Energies 2024, 17(14), 3544", "Referenční teplota tabulkového údaje je 100 °C."),
}


def get_thermal_medium(key: str) -> ThermalMedium:
    try:
        return THERMAL_MEDIA[key]
    except KeyError as exc:
        raise ValueError(f"Neznámé akumulační médium: {key}") from exc


@dataclass(frozen=True)
class PackedBedSizing:
    particle_volume_m3: float
    packed_volume_m3: float
    cross_section_m2: float
    vessel_inner_diameter_m: float


def size_packed_bed(mass_kg: float, particle_density_kg_m3: float,
                    bed_height_m: float, void_fraction: float = 0.40) -> PackedBedSizing:
    values = (mass_kg, particle_density_kg_m3, bed_height_m, void_fraction)
    if not all(isfinite(x) for x in values) or min(values[:3]) <= 0 or not 0 < void_fraction < 1:
        raise ValueError("Neplatná hmotnost, hustota, výška nebo pórovitost.")
    particle_volume = mass_kg / particle_density_kg_m3
    packed_volume = particle_volume / (1 - void_fraction)
    area = packed_volume / bed_height_m
    return PackedBedSizing(particle_volume, packed_volume, area, (4 * area / pi) ** 0.5)


def sensible_capacity_kwh_th(mass_kg: float, cp_kj_kg_k: float,
                             cold_c: float, hot_c: float) -> float:
    if not all(isfinite(x) for x in (mass_kg, cp_kj_kg_k, cold_c, hot_c)):
        raise ValueError("Vstupy musí být konečné.")
    if mass_kg < 0 or cp_kj_kg_k <= 0 or hot_c < cold_c:
        raise ValueError("Neplatná hmotnost, cp nebo teplotní rozsah.")
    return mass_kg * cp_kj_kg_k * (hot_c - cold_c) / 3600


def make_sand_bed_spec(medium_key: str, *, mass_kg: float, bed_height_m: float,
                       particle_diameter_m: float, void_fraction: float = 0.40,
                       specific_heat_override_kj_kg_k: float | None = None,
                       particle_density_override_kg_m3: float | None = None,
                       **model_options: object) -> SandBedSpec:
    medium = get_thermal_medium(medium_key)
    return SandBedSpec(
        sand_mass_kg=mass_kg, bed_height_m=bed_height_m,
        particle_diameter_m=particle_diameter_m,
        particle_density_kg_m3=(particle_density_override_kg_m3 if particle_density_override_kg_m3 is not None else medium.particle_density_kg_m3),
        specific_heat_kj_kg_k=(specific_heat_override_kj_kg_k if specific_heat_override_kj_kg_k is not None else medium.specific_heat_kj_kg_k),
        void_fraction=void_fraction, **model_options,
    )


@dataclass(frozen=True)
class InsulationLoss:
    ua_w_k: float
    final_mean_temperature_c: float
    heat_lost_kwh_th: float


def estimate_idle_loss(mass_kg: float, cp_kj_kg_k: float, initial_c: float,
                       ambient_c: float, hours: float, u_w_m2_k: float,
                       area_m2: float) -> InsulationLoss:
    vals = (mass_kg, cp_kj_kg_k, initial_c, ambient_c, hours, u_w_m2_k, area_m2)
    if not all(isfinite(x) for x in vals) or mass_kg <= 0 or cp_kj_kg_k <= 0 or hours < 0 or u_w_m2_k < 0 or area_m2 < 0:
        raise ValueError("Neplatné vstupy tepelné ztráty.")
    ua = u_w_m2_k * area_m2
    capacity_j_k = mass_kg * cp_kj_kg_k * 1000
    final = initial_c if ua == 0 or hours == 0 else ambient_c + (initial_c - ambient_c) * exp(-ua * hours * 3600 / capacity_j_k)
    lost = mass_kg * cp_kj_kg_k * (initial_c - final) / 3600
    return InsulationLoss(ua, final, lost)


@dataclass(frozen=True)
class StorageEconomics:
    material_capex: float
    total_capex: float
    annualized_capex: float
    annual_opex: float
    levelized_heat_cost_per_kwh: float


def evaluate_storage_economics(*, mass_kg: float, material_price_per_kg: float,
        vessel_insulation_capex: float, heater_exchanger_capex: float,
        lifetime_years: int, discount_rate: float, annual_maintenance_cost: float,
        annual_fan_electricity_kwh: float, electricity_price_per_kwh: float,
        annual_useful_heat_kwh_th: float) -> StorageEconomics:
    vals = (mass_kg, material_price_per_kg, vessel_insulation_capex,
            heater_exchanger_capex, discount_rate, annual_maintenance_cost,
            annual_fan_electricity_kwh, electricity_price_per_kwh, annual_useful_heat_kwh_th)
    if not all(isfinite(x) for x in vals) or min(vals[:4]) < 0 or min(vals[5:]) < 0:
        raise ValueError("Ekonomické vstupy musí být konečné a náklady/energie nezáporné.")
    if lifetime_years <= 0 or not 0 <= discount_rate < 1 or annual_useful_heat_kwh_th <= 0:
        raise ValueError("Neplatná životnost, diskont nebo roční dodávka tepla.")
    material = mass_kg * material_price_per_kg
    capex = material + vessel_insulation_capex + heater_exchanger_capex
    crf = 1 / lifetime_years if discount_rate == 0 else discount_rate * (1 + discount_rate) ** lifetime_years / ((1 + discount_rate) ** lifetime_years - 1)
    opex = annual_maintenance_cost + annual_fan_electricity_kwh * electricity_price_per_kwh
    return StorageEconomics(material, capex, capex * crf, opex, (capex * crf + opex) / annual_useful_heat_kwh_th)
