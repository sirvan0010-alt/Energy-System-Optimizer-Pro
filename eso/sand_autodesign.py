"""Simple-input automatic preliminary designer for a packed-bed sand heat store."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, pi

from .sand_material_catalog import (
    SAND_MATERIAL_CATALOG,
    get_sand_material_catalog_entry,
)


@dataclass(frozen=True)
class SandAutoDesignInput:
    application: str
    annual_heat_demand_kwh: float
    annual_dhw_demand_kwh: float
    charging_source: str
    available_charge_power_kw: float
    autonomy_days: float
    material_key: str = "automatic"
    sizing_preference: str = "balanced"
    heat_delivery: str = "house"
    ambient_temperature_c: float = 20.0


@dataclass(frozen=True)
class SandAutoDesignVariant:
    name: str
    autonomy_days: float
    target_delivered_heat_kwh_th: float
    nominal_capacity_kwh_th: float
    sand_mass_kg: float
    sand_volume_m3: float
    cylinder_height_m: float
    cylinder_diameter_m: float
    estimated_surface_area_m2: float
    estimated_standing_loss_kw: float
    estimated_charge_time_hours: float
    material_name: str
    material_data_quality: str
    warnings: tuple[str, ...]
    material_catalog_key: str
    material_source_reference: str
    bulk_density_used_kg_m3: float
    bulk_density_min_kg_m3: float
    bulk_density_max_kg_m3: float
    missing_thermal_properties: tuple[str, ...]


@dataclass(frozen=True)
class SandAutoDesignResult:
    daily_heat_demand_kwh_th: float
    selected_variant: SandAutoDesignVariant
    variants: tuple[SandAutoDesignVariant, ...]
    assumptions: tuple[str, ...]


# Backward-compatible aliases for the original questionnaire keys. New projects
# should use the supplier-sourced catalog keys directly.
_LEGACY_MATERIAL_KEYS = {
    "pool_filter_0_4_0_8": "evers_quartz_0_4_0_8",
    "coarse_silica_0_8_2": "evers_quartz_1_0_1_6",
    "silica_grit_2_5": "evers_quartz_2_0_3_15",
}
_SCREENING_CP_KJ_KG_K = 0.84
_USABLE_FRACTION = 0.80
_MIN_TEMPERATURE_C = 80.0
_MAX_TEMPERATURE_C = 450.0
_INSULATION_U_W_M2_K = 0.20
_HEATER_EFFICIENCY = 0.98
_HEIGHT_TO_DIAMETER = 1.5


def _validate_nonnegative(name: str, value: float, allow_zero: bool = True) -> None:
    if not isfinite(value) or value < 0 or (not allow_zero and value == 0):
        raise ValueError(f"{name} must be finite and {'>= 0' if allow_zero else '> 0'}")


def _resolve_material_key(material_key: str) -> str:
    if material_key == "automatic":
        return "evers_quartz_0_4_0_8"
    return _LEGACY_MATERIAL_KEYS.get(material_key, material_key)


def _variant(name, days, daily_heat, charge_power, ambient, material_key):
    material = get_sand_material_catalog_entry(material_key)
    if (
        material.bulk_density_min_kg_m3 is None
        or material.bulk_density_max_kg_m3 is None
    ):
        raise ValueError(
            f"Material {material.key} has no supplier bulk-density range for screening"
        )
    # Midpoint is a transparent screening convention, not a measured packing
    # density for the actual vessel or filling procedure.
    bulk_density = (
        material.bulk_density_min_kg_m3 + material.bulk_density_max_kg_m3
    ) / 2.0
    cp = _SCREENING_CP_KJ_KG_K
    delivered = daily_heat * days
    nominal = delivered / _USABLE_FRACTION
    mass = nominal * 3600.0 / (cp * (_MAX_TEMPERATURE_C - _MIN_TEMPERATURE_C))
    volume = mass / bulk_density
    diameter = (4.0 * volume / (pi * _HEIGHT_TO_DIAMETER)) ** (1.0 / 3.0)
    height = _HEIGHT_TO_DIAMETER * diameter
    radius = diameter / 2.0
    area = 2.0 * pi * radius * height + 2.0 * pi * radius * radius
    mean_temperature = (_MIN_TEMPERATURE_C + _MAX_TEMPERATURE_C) / 2.0
    loss_kw = (
        _INSULATION_U_W_M2_K * area * max(0.0, mean_temperature - ambient) / 1000.0
    )
    charge_hours = (
        nominal / (charge_power * _HEATER_EFFICIENCY)
        if charge_power > 0 else float("inf")
    )
    warnings = (
        "cp=0,84 kJ/(kg K) je screeningový předpoklad; katalog pro tuto frakci neobsahuje cp(T).",
        "Sypná hustota je uprostřed dodavatelského rozsahu 1400–1600 kg/m3; skutečná hodnota závisí na šarži a plnění.",
        "Dodavatelská data nejsou certifikátem konkrétní šarže; materiál nemá laboratorní tepelné křivky.",
        "Teplotní rozsah 80–450 °C je předpoklad; skutečné limity určuje konstrukce a bezpečnostní posouzení.",
        "Ztráty předpokládají konstantní U=0,20 W/(m2 K); neobsahují tepelné mosty ani prostupy.",
        "Výkon do domu musí potvrdit výměník, průtok, teplotní přiblížení a otopná soustava.",
        "Zdroj nabíjení a způsob předávání tepla jsou evidovány jako zadání; provozní strategie se zde ještě nesimuluje.",
        "Rozměry popisují pouze geometrii lože, bez izolace, pláště, topných těles a servisního prostoru.",
    )
    if charge_power <= 0:
        warnings += ("Není zadán nabíjecí výkon; dobu nabíjení nelze určit.",)
    return SandAutoDesignVariant(
        name=name,
        autonomy_days=days,
        target_delivered_heat_kwh_th=delivered,
        nominal_capacity_kwh_th=nominal,
        sand_mass_kg=mass,
        sand_volume_m3=volume,
        cylinder_height_m=height,
        cylinder_diameter_m=diameter,
        estimated_surface_area_m2=area,
        estimated_standing_loss_kw=loss_kw,
        estimated_charge_time_hours=charge_hours,
        material_name=f"{material.material_name} {material.grade}",
        material_data_quality="ASSUMED_SCREENING",
        warnings=warnings,
        material_catalog_key=material.key,
        material_source_reference=material.source_reference,
        bulk_density_used_kg_m3=bulk_density,
        bulk_density_min_kg_m3=material.bulk_density_min_kg_m3,
        bulk_density_max_kg_m3=material.bulk_density_max_kg_m3,
        missing_thermal_properties=material.missing_thermal_properties,
    )


def design_sand_battery(inputs: SandAutoDesignInput) -> SandAutoDesignResult:
    if inputs.application not in {"heating", "dhw", "both"}:
        raise ValueError("application must be heating, dhw or both")
    if inputs.charging_source not in {"pv", "grid", "both", "other"}:
        raise ValueError("unsupported charging_source")
    if inputs.sizing_preference not in {
        "economical", "balanced", "autonomy", "energy_efficiency"
    }:
        raise ValueError("invalid sizing_preference")
    if inputs.heat_delivery not in {"house", "buffer", "compare"}:
        raise ValueError("heat_delivery must be house, buffer or compare")
    _validate_nonnegative("annual_heat_demand_kwh", inputs.annual_heat_demand_kwh)
    _validate_nonnegative("annual_dhw_demand_kwh", inputs.annual_dhw_demand_kwh)
    _validate_nonnegative("available_charge_power_kw", inputs.available_charge_power_kw)
    _validate_nonnegative("autonomy_days", inputs.autonomy_days, allow_zero=False)
    if not isfinite(inputs.ambient_temperature_c):
        raise ValueError("ambient_temperature_c must be finite")

    material_key = _resolve_material_key(inputs.material_key)
    if material_key not in SAND_MATERIAL_CATALOG:
        raise ValueError("unknown material_key")

    annual = (
        inputs.annual_heat_demand_kwh if inputs.application == "heating"
        else inputs.annual_dhw_demand_kwh if inputs.application == "dhw"
        else inputs.annual_heat_demand_kwh + inputs.annual_dhw_demand_kwh
    )
    if annual <= 0:
        raise ValueError("selected annual heat demand must be greater than zero")
    daily = annual / 365.0
    days = inputs.autonomy_days
    variants = (
        _variant(
            "Ekonomická", max(0.25, days * 0.5), daily,
            inputs.available_charge_power_kw, inputs.ambient_temperature_c, material_key,
        ),
        _variant(
            "Vyvážená", days, daily, inputs.available_charge_power_kw,
            inputs.ambient_temperature_c, material_key,
        ),
        _variant(
            "Energeticky výhodná (vyšší autonomie)", days * 2.0, daily,
            inputs.available_charge_power_kw, inputs.ambient_temperature_c, material_key,
        ),
    )
    selected = {
        "economical": 0, "balanced": 1, "autonomy": 2, "energy_efficiency": 2
    }[inputs.sizing_preference]
    assumptions = (
        "Průměrná denní potřeba = roční potřeba / 365; sezónnost a hodinové špičky nejsou zahrnuty.",
        "Autonomie znamená průměrné dny tepelné potřeby, nikoli záruku dodávky při mrazu.",
        "Využitelný podíl 80 % je předpoklad; později jej nahradí detailní simulace a omezení výměníku.",
        "Energeticky výhodná varianta používá větší objem; nižší relativní ztráty na kWh kapacity nejsou totéž co vyšší účinnost cyklu.",
        "cp=0,84 kJ/(kg K), střed sypné hustoty z dodavatelského rozsahu a U=0,20 W/(m2 K) jsou screeningové hodnoty.",
        "Dodavatelský katalog zatím neobsahuje cp(T), lambda částic ani lambda_eff(T) pro konkrétní šarži.",
        "Výsledek není stavební, tlakový ani požárně-bezpečnostní projekt.",
    )
    return SandAutoDesignResult(daily, variants[selected], variants, assumptions)
