"""Validated adapter from the Czech questionnaire to the project model.

The envelope deliberately preserves answers and provenance that the current
screening ProjectConfig cannot yet represent. It does not claim that every
technology is connected to a physical solver.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from math import isfinite
from typing import Any

from .config import AutomationSelection, ProjectConfig, TechnologySelection
from .questionnaire import QUESTIONNAIRE_SECTIONS, default_questionnaire_values
from .sand_autodesign import SandAutoDesignInput

SCHEMA_VERSION = "1.0.0"

_MODE_MAP = {
    "Automaticky posoudit": "auto",
    "Automaticky navrhnout": "auto",
    "Upřednostnit": "auto",
    "Povinně zahrnout": "enabled",
    "Již instalováno": "enabled",
    "Již instalována": "enabled",
    "Vyloučit": "disabled",
}

_TECH_FIELDS = {
    "pv": "pv_mode",
    "wind": "wind_mode",
    "heat_pump": "heat_pump_mode",
    "electric_battery": "battery_mode",
    "hot_water_storage": "water_storage_mode",
    "sand_storage": "sand_storage_mode",
    "ev_smart_charging": "ev_mode",
    "micro_hydro": "micro_hydro_mode",
}


@dataclass(frozen=True)
class InputProvenance:
    source: str
    confidence: str
    confirmed: bool
    note_cs: str


@dataclass
class ProjectEnvelope:
    schema_version: str
    config: ProjectConfig
    questionnaire_answers: dict[str, Any]
    input_provenance: dict[str, InputProvenance]
    technology_modes: dict[str, str]
    technology_priorities: tuple[str, ...]
    installed_technologies: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "config": asdict(self.config),
            "questionnaire_answers": self.questionnaire_answers,
            "input_provenance": {
                key: asdict(value) for key, value in self.input_provenance.items()
            },
            "technology_modes": self.technology_modes,
            "technology_priorities": list(self.technology_priorities),
            "installed_technologies": list(self.installed_technologies),
        }


def validate_questionnaire_values(values: dict[str, Any]) -> None:
    fields = {
        field.key: field
        for section in QUESTIONNAIRE_SECTIONS
        for field in section.fields
    }
    missing = set(fields) - set(values)
    unknown = set(values) - set(fields)
    if missing:
        raise ValueError(f"Missing questionnaire fields: {', '.join(sorted(missing))}")
    if unknown:
        raise ValueError(f"Unknown questionnaire fields: {', '.join(sorted(unknown))}")

    for key, field in fields.items():
        value = values[key]
        if field.kind == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{key} must be a number")
            if not isfinite(float(value)) or float(value) < 0:
                raise ValueError(f"{key} must be finite and >= 0")
        elif field.kind == "boolean":
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be boolean")
        elif field.kind == "select":
            if value not in field.options:
                raise ValueError(f"{key} must be one of the configured options")
        elif field.kind == "text":
            if not isinstance(value, str):
                raise ValueError(f"{key} must be text")

    for key in ("target_self_sufficiency_pct", "ev_departure_soc_pct"):
        if key in values and not 0 <= float(values[key]) <= 100:
            raise ValueError(f"{key} must be between 0 and 100")


def _building_type(label: str) -> str:
    return {
        "Rodinný dům": "detached_house",
        "Chata": "cottage",
        "Bytový dům": "apartment_building",
        "Dílna / malá firma": "workshop_or_small_business",
        "Samostatný ostrovní objekt": "off_grid_property",
    }.get(label, "unspecified")


def build_project_envelope(
    values: dict[str, Any],
    *,
    confirmed: bool = False,
    project_name: str = "Můj energetický projekt",
) -> ProjectEnvelope:
    """Validate answers and map supported fields into ProjectConfig.

    Values not represented by ProjectConfig remain intact in the envelope.
    Technology preference/installed state is preserved separately so the
    three-state legacy selector cannot silently erase the user's intent.
    """
    validate_questionnaire_values(values)
    defaults = default_questionnaire_values()
    provenance: dict[str, InputProvenance] = {}
    demand_source = str(values["demand_data_quality"])
    for section in QUESTIONNAIRE_SECTIONS:
        for field in section.fields:
            value = values[field.key]
            if confirmed:
                source, confidence = "user_confirmed", "user_declared"
                note = "Uživatel výslovně potvrdil zadanou hodnotu."
            elif value == defaults[field.key]:
                source, confidence = "illustrative_default", "not_project_data"
                note = "Výchozí ukázková hodnota; nesmí být považována za údaj objektu."
            else:
                source, confidence = "user_input_unconfirmed", "unverified"
                note = "Uživatelský vstup bez výslovného potvrzení."
            if field.key in {
                "annual_electricity_kwh", "annual_space_heat_kwh", "annual_dhw_kwh",
                "annual_cooling_kwh", "design_heat_loss_kw", "peak_electric_load_kw",
            }:
                note += f" Deklarovaný původ spotřeby: {demand_source}."
            provenance[field.key] = InputProvenance(
                source=source, confidence=confidence, confirmed=confirmed, note_cs=note
            )

    modes = {key: str(values[field]) for key, field in _TECH_FIELDS.items()}
    v2x_mode = str(values["ev_v2x_mode"])
    modes["v2h"] = {
        "Automaticky ověřit kompatibilitu": "Automaticky posoudit",
        "V2H požaduji": "Povinně zahrnout",
        "V2G požaduji": "Povinně zahrnout",
        "Nepoužívat": "Vyloučit",
    }[v2x_mode]
    boiler_choice = str(values["boiler_mode"])
    modes["biomass_backup"] = (
        "Automaticky posoudit" if boiler_choice == "Automaticky vybrat"
        else "Povinně zahrnout" if boiler_choice in {"Dřevo", "Pelety", "Štěpka"}
        else "Vyloučit"
    )
    for key in ("pv",):
        if modes[key] not in _MODE_MAP:
            raise ValueError(f"Unsupported technology mode for {key}: {modes[key]}")
    for key, mode in modes.items():
        if mode not in _MODE_MAP:
            raise ValueError(f"Unsupported technology mode for {key}: {mode}")

    priorities = tuple(key for key, mode in modes.items() if mode == "Upřednostnit")
    installed = tuple(
        key for key, mode in modes.items()
        if mode in {"Již instalováno", "Již instalována"}
    )
    tech = TechnologySelection(**{
        key: _MODE_MAP[mode] for key, mode in modes.items()
    })
    platform = {
        "Doporučit podle projektu": "recommend",
        "Loxone": "loxone",
        "Siemens LOGO!": "siemens_logo",
        "Siemens S7": "siemens_s7",
        "Home Assistant": "home_assistant",
        "Jiné PLC / EMS": "custom",
        "Bez centrálního řízení": "none",
    }.get(str(values["automation_platform"]), "recommend")
    protocol_label = str(values["automation_protocols"])
    protocols = {
        "Automaticky vybrat": ["Modbus TCP", "MQTT"],
        "Modbus TCP/RTU": ["Modbus TCP", "Modbus RTU"],
        "MQTT": ["MQTT"],
        "OPC UA": ["OPC UA"],
        "Digitální/analogové I/O": ["Digital I/O", "Analog I/O"],
        "Kombinace": ["Modbus TCP", "MQTT", "OPC UA", "Digital I/O"],
    }[protocol_label]
    config = ProjectConfig(
        name=project_name,
        building_type=_building_type(str(values["building_type"])),
        country="CZ",
        annual_electricity_kwh=float(values["annual_electricity_kwh"]),
        annual_heating_demand_kwh=float(values["annual_space_heat_kwh"]),
        annual_dhw_kwh=float(values["annual_dhw_kwh"]),
        ev_annual_km=float(values["ev_annual_km"]),
        ev_consumption_kwh_per_100km=float(values["ev_consumption_kwh_100km"]),
        grid_available=bool(values["grid_available"]),
        grid_import_limit_kw=float(values["grid_import_limit_kw"]),
        roof_pv_area_m2=float(values["pv_roof_area_m2"]),
        target_self_sufficiency_pct=float(values["target_self_sufficiency_pct"]),
        objective={
            "Nejnižší investice": "lowest_capex",
            "Nejnižší celkové náklady za životnost": "lowest_lifecycle_cost",
            "Maximální soběstačnost": "self_sufficiency",
            "Maximální odolnost při výpadku": "resilience",
            "Nejnižší emise": "lowest_emissions",
            "Vyvážený kompromis": "balanced",
        }[str(values["design_objective"])],
        technologies=tech,
        automation=AutomationSelection(
            platform=platform,
            protocols=protocols,
            include_io_list=True,
            include_control_concept=True,
        ),
    )
    config.validate()
    return ProjectEnvelope(
        schema_version=SCHEMA_VERSION,
        config=config,
        questionnaire_answers=dict(values),
        input_provenance=provenance,
        technology_modes=modes,
        technology_priorities=priorities,
        installed_technologies=installed,
    )


def build_sand_battery_design_input(values: dict[str, Any]) -> SandAutoDesignInput:
    """Map the shared questionnaire answers to the existing sand auto-designer."""
    validate_questionnaire_values(values)
    application = {
        "Vytápění domu": "heating",
        "Ohřev teplé vody": "dhw",
        "Vytápění + teplá voda": "both",
    }[str(values["sand_application"])]
    charging_source = {
        "Fotovoltaika": "pv",
        "Elektřina ze sítě / nízký tarif": "grid",
        "FVE + síť": "both",
        "Jiný zdroj tepla": "other",
    }[str(values["sand_charging_source"])]
    material_key = {
        "Automaticky vybrat": "automatic",
        "Křemičitý filtrační písek 0,4–0,8 mm": "pool_filter_0_4_0_8",
        "Hrubší křemičitý písek 0,8–2 mm": "coarse_silica_0_8_2",
        "Křemičitý granulát 2–5 mm": "silica_grit_2_5",
    }[str(values["sand_material_key"])]
    preference = {
        "Ekonomická varianta": "economical",
        "Energeticky výhodná varianta": "energy_efficiency",
        "Kompromisní varianta": "balanced",
    }[str(values["sand_sizing_preference"])]
    delivery = {
        "Přímo do topného systému": "house",
        "Přes akumulační nádrž": "buffer",
        "Porovnat obě varianty": "compare",
    }[str(values["sand_heat_delivery"])]
    return SandAutoDesignInput(
        application=application,
        annual_heat_demand_kwh=float(values["annual_space_heat_kwh"]),
        annual_dhw_demand_kwh=float(values["annual_dhw_kwh"]),
        charging_source=charging_source,
        available_charge_power_kw=float(values["sand_available_charge_power_kw"]),
        autonomy_days=float(values["sand_storage_autonomy_days"]),
        material_key=material_key,
        sizing_preference=preference,
        heat_delivery=delivery,
    )
