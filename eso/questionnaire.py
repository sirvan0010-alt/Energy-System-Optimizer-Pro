"""Metadata-driven Czech questionnaire shared by all ESO technology families."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

FieldKind = Literal["number", "select", "text", "boolean"]

@dataclass(frozen=True)
class QuestionnaireField:
    key: str
    label_cs: str
    kind: FieldKind
    default: object
    unit: str = ""
    options: tuple[str, ...] = ()
    help_cs: str = ""
    advanced: bool = False

@dataclass(frozen=True)
class QuestionnaireSection:
    key: str
    title_cs: str
    description_cs: str
    technology_family: str
    fields: tuple[QuestionnaireField, ...]

def _n(key, label, default, unit="", help_cs="", advanced=False):
    return QuestionnaireField(key, label, "number", default, unit, (), help_cs, advanced)

def _s(key, label, default, options, help_cs="", advanced=False):
    return QuestionnaireField(key, label, "select", default, "", tuple(options), help_cs, advanced)

def _t(key, label, default="", help_cs="", advanced=False):
    return QuestionnaireField(key, label, "text", default, "", (), help_cs, advanced)

def _b(key, label, default=False, help_cs=""):
    return QuestionnaireField(key, label, "boolean", default, "", (), help_cs, False)

TECHNOLOGY_MODES = ("Automaticky posoudit", "Upřednostnit", "Povinně zahrnout", "Již instalováno", "Vyloučit")

QUESTIONNAIRE_SECTIONS = (
    QuestionnaireSection("property", "Nemovitost a lokalita", "Základní údaje o objektu a místě instalace.", "cross_cutting", (
        _s("building_type", "Typ objektu", "Rodinný dům", ("Rodinný dům", "Chata", "Bytový dům", "Dílna / malá firma", "Samostatný ostrovní objekt")),
        _t("location", "Obec nebo adresa objektu", "Česká republika", "Přesnou polohu a mapový bod musí uživatel potvrdit."),
        _s("operation_mode", "Provozní režim", "Připojeno k síti", ("Připojeno k síti", "Záloha při výpadku", "Hybridní / ostrovně schopný", "Plně ostrovní")),
        _n("available_indoor_area_m2", "Dostupná technická plocha uvnitř", 10, "m²"),
        _n("available_outdoor_area_m2", "Dostupná plocha venku", 20, "m²"),
    )),
    QuestionnaireSection("demand", "Spotřeba a potřeba energie", "Přednost mají faktury a naměřená data.", "cross_cutting", (
        _n("annual_electricity_kwh", "Roční spotřeba elektřiny", 5000, "kWh/rok"),
        _n("annual_space_heat_kwh", "Roční potřeba tepla na vytápění", 12000, "kWh/rok"),
        _n("annual_dhw_kwh", "Roční potřeba tepla na teplou vodu", 2500, "kWh/rok"),
        _n("annual_cooling_kwh", "Roční potřeba chlazení", 0, "kWh/rok"),
        _s("demand_data_quality", "Původ údajů o spotřebě", "Odhad uživatele", ("Naměřeno / faktury", "Energetický štítek / výpočet", "Odhad uživatele")),
        _n("design_heat_loss_kw", "Výpočtová tepelná ztráta objektu", 0, "kW", "Pokud ji neznáte, ponechte 0.", True),
        _n("peak_electric_load_kw", "Maximální současný elektrický příkon", 0, "kW", "Volitelné.", True),
    )),
    QuestionnaireSection("grid_tariff", "Elektrická přípojka a tarif", "Omezení přípojky a časové ceny ovlivňují řízení i návratnost.", "grid", (
        _b("grid_available", "Je objekt připojen k distribuční síti?", True),
        _n("grid_import_limit_kw", "Maximální dostupný příkon", 3.68, "kW"),
        _s("tariff_type", "Typ tarifu", "Neznámý / doplnit později", ("Neznámý / doplnit později", "Jednotarif", "Dvoutarif", "Dynamická hodinová cena")),
        _s("tariff_strategy", "Strategie nákupu elektřiny", "Optimalizovat cenu", ("Optimalizovat cenu", "Preferovat nízký tarif", "Omezit odběr ve špičce", "Bez optimalizace")),
        _n("low_tariff_hours", "Doba nízkého tarifu", 0, "h/den", advanced=True),
        _n("electricity_price_high", "Cena ve vysokém tarifu", 0, "Kč/kWh", advanced=True),
        _n("electricity_price_low", "Cena v nízkém tarifu", 0, "Kč/kWh", advanced=True),
    )),
    QuestionnaireSection("pv", "Fotovoltaika", "Program odhadne výkon podle střechy, lokality, omezení sítě a spotřeby.", "pv", (
        _s("pv_mode", "Jak s fotovoltaikou naložit?", "Automaticky navrhnout", ("Automaticky navrhnout", "Upřednostnit", "Povinně zahrnout", "Již instalována", "Vyloučit")),
        _n("pv_roof_area_m2", "Využitelná plocha střechy", 60, "m²"),
        _s("pv_roof_orientation", "Orientace střechy", "Více orientací / nevím", ("Jih", "Východ", "Západ", "Východ + západ", "Více orientací / nevím")),
        _n("pv_roof_tilt_deg", "Sklon střechy", 30, "°", advanced=True),
        _s("pv_shading", "Stínění", "Nevím / automaticky prověřit", ("Bez významného stínění", "Částečné stínění", "Výrazné stínění", "Nevím / automaticky prověřit")),
        _n("pv_existing_kwp", "Stávající výkon FVE", 0, "kWp"),
        _n("pv_export_limit_kw", "Limit přetoků do sítě", 0, "kW", "0 znamená neznámý limit.", True),
    )),
    QuestionnaireSection("wind", "Větrná elektrárna", "Nutná je výška stožáru, místní profil větru a překážky.", "wind", (
        _s("wind_mode", "Zahrnutí větru", "Automaticky posoudit", TECHNOLOGY_MODES),
        _n("wind_hub_height_m", "Uvažovaná výška náboje", 10, "m"),
        _s("wind_site_exposure", "Otevřenost lokality", "Nevím", ("Otevřená krajina", "Okraj obce", "Zástavba / překážky", "Nevím")),
        _b("wind_noise_constraints", "Platí omezení hluku nebo odstupů?"),
        _n("wind_existing_kw", "Stávající výkon větrné elektrárny", 0, "kW"),
    )),
    QuestionnaireSection("micro_hydro", "Mikrovodní elektrárna", "Zahrnout pouze tehdy, pokud existuje legálně využitelný a změřený vodní tok a spád.", "micro_hydro", (
        _s("micro_hydro_mode", "Zahrnutí mikrovodního zdroje", "Automaticky posoudit", TECHNOLOGY_MODES),
        _n("micro_hydro_head_m", "Využitelný spád", 0, "m"),
        _n("micro_hydro_flow_l_s", "Minimální využitelný průtok", 0, "l/s"),
        _n("micro_hydro_operating_hours", "Odhad hodin provozu za rok", 0, "h/rok"),
        _b("micro_hydro_permits_confirmed", "Jsou ověřena povolení a ekologická omezení?"),
    )),
    QuestionnaireSection("heat_pump", "Tepelné čerpadlo", "Dimenzování vychází z tepelné ztráty, otopné soustavy a teplotního spádu.", "heat_pump", (
        _s("heat_pump_mode", "Zahrnutí tepelného čerpadla", "Automaticky posoudit", TECHNOLOGY_MODES),
        _s("heat_pump_type", "Typ čerpadla", "Automaticky vybrat", ("Automaticky vybrat", "Vzduch–voda", "Vzduch–vzduch", "Země–voda", "Voda–voda")),
        _s("emitter_type", "Stávající otopná soustava", "Nevím / kombinace", ("Podlahové vytápění", "Radiátory", "Fan-coily", "Teplovzdušné vytápění", "Nevím / kombinace")),
        _n("heating_supply_temp_c", "Požadovaná teplota topné vody", 45, "°C", advanced=True),
        _n("heat_pump_existing_kw", "Stávající výkon tepelného čerpadla", 0, "kW"),
        _b("heat_pump_cooling", "Požadovat také chlazení"),
    )),
    QuestionnaireSection("heat_sources", "Další zdroje tepla", "Posouzení podle dostupnosti paliva, nákladů a emisí.", "thermal_generation", (
        _s("boiler_mode", "Zdroje tepla k posouzení", "Automaticky vybrat", ("Automaticky vybrat", "Elektrický kotel / patrona", "Zemní plyn", "LPG", "Dřevo", "Pelety", "Štěpka", "Dálkové teplo", "Odpadní teplo", "Krbová vložka / kamna", "Bez dalšího zdroje")),
        _n("existing_boiler_kw", "Stávající výkon kotle / zdroje", 0, "kW"),
        _s("fuel_availability", "Dostupnost paliva", "Nevím", ("Zemní plyn", "LPG", "Dřevo", "Pelety", "Štěpka", "Dálkové teplo", "Nevím")),
    )),
    QuestionnaireSection("storage", "Akumulace energie", "Každý typ úložiště se dimenzuje podle vlastního fyzikálního modelu.", "storage", (
        _s("battery_mode", "Elektrická baterie", "Automaticky posoudit", TECHNOLOGY_MODES),
        _s("battery_chemistry", "Chemie baterie", "Automaticky vybrat", ("Automaticky vybrat", "LFP", "Jiná Li-ion", "Jiná technologie")),
        _n("battery_backup_hours", "Požadovaná záloha elektřiny", 8, "h"),
        _s("water_storage_mode", "Vodní akumulace", "Automaticky posoudit", TECHNOLOGY_MODES),
        _n("water_storage_autonomy_hours", "Požadovaná autonomie vodní akumulace", 12, "h"),
        _s("sand_storage_mode", "Písková baterie", "Automaticky posoudit", TECHNOLOGY_MODES),
        _n("sand_storage_autonomy_days", "Požadovaná autonomie pískové baterie", 1, "dny"),
        _s("sand_application", "Využití pískové baterie", "Vytápění + teplá voda", ("Vytápění domu", "Ohřev teplé vody", "Vytápění + teplá voda")),
        _s("sand_charging_source", "Zdroj nabíjení pískové baterie", "FVE + síť", ("Fotovoltaika", "Elektřina ze sítě / nízký tarif", "FVE + síť", "Jiný zdroj tepla")),
        _n("sand_available_charge_power_kw", "Dostupný nabíjecí výkon", 8, "kW"),
        _s("sand_material_key", "Materiál pískové baterie", "Automaticky vybrat", ("Automaticky vybrat", "Křemičitý filtrační písek 0,4–0,8 mm", "Hrubší křemičitý písek 0,8–2 mm", "Křemičitý granulát 2–5 mm")),
        _s("sand_sizing_preference", "Priorita návrhu pískové baterie", "Kompromisní varianta", ("Ekonomická varianta", "Energeticky výhodná varianta", "Kompromisní varianta")),
        _s("sand_heat_delivery", "Předávání tepla z pískové baterie", "Porovnat obě varianty", ("Přímo do topného systému", "Přes akumulační nádrž", "Porovnat obě varianty")),
        _s("thermal_storage_delivery", "Předávání tepla z akumulace", "Porovnat obě varianty", ("Přímo do topného systému", "Přes akumulační nádrž", "Porovnat obě varianty")),
        _s("pcm_storage_mode", "Akumulace PCM", "Automaticky posoudit", TECHNOLOGY_MODES),
    )),
    QuestionnaireSection("ev", "Elektromobil a nabíjení", "Zohlední se nájezd, doba parkování, nabíjecí výkon a V2X kompatibilita.", "mobility", (
        _s("ev_mode", "Chytré nabíjení elektromobilu", "Automaticky posoudit", TECHNOLOGY_MODES),
        _n("ev_annual_km", "Roční nájezd", 12000, "km/rok"),
        _n("ev_consumption_kwh_100km", "Spotřeba elektromobilu", 18, "kWh/100 km"),
        _n("ev_charger_power_kw", "Výkon domácí nabíječky", 11, "kW"),
        _s("ev_v2x_mode", "Obousměrné nabíjení V2H/V2G", "Automaticky ověřit kompatibilitu", ("Automaticky ověřit kompatibilitu", "V2H požaduji", "V2G požaduji", "Nepoužívat")),
        _n("ev_departure_soc_pct", "Požadované nabití před odjezdem", 80, "%", advanced=True),
    )),
    QuestionnaireSection("automation", "Automatizace a řízení domu", "Návrh řídicí logiky, měření, akčních členů a komunikačních rozhraní.", "automation", (
        _s("automation_platform", "Řídicí platforma", "Doporučit podle projektu", ("Doporučit podle projektu", "Loxone", "Siemens LOGO!", "Siemens S7", "Home Assistant", "Jiné PLC / EMS", "Bez centrálního řízení")),
        _s("automation_protocols", "Preferovaná komunikace", "Automaticky vybrat", ("Automaticky vybrat", "Modbus TCP/RTU", "MQTT", "OPC UA", "Digitální/analogové I/O", "Kombinace")),
        _b("automation_local_first", "Preferovat lokální řízení bez závislosti na cloudu", True),
        _b("automation_read_only_first", "Nová zařízení nejprve připojit pouze pro čtení", True),
        _b("automation_safety_independent", "Bezpečnostní ochrany musí fungovat nezávisle na EMS", True),
    )),
    QuestionnaireSection("objectives", "Cíle a omezení návrhu", "Optimalizátor porovná technicky proveditelné varianty podle priorit.", "cross_cutting", (
        _s("design_objective", "Hlavní priorita", "Vyvážený kompromis", ("Nejnižší investice", "Nejnižší celkové náklady za životnost", "Maximální soběstačnost", "Maximální odolnost při výpadku", "Nejnižší emise", "Vyvážený kompromis")),
        _n("budget_czk", "Investiční rozpočet", 0, "Kč", "0 znamená bez limitu."),
        _n("target_self_sufficiency_pct", "Cílová roční soběstačnost", 70, "%"),
        _n("target_backup_days", "Požadovaná autonomie při výpadku", 1, "dny"),
        _b("allow_grid_export", "Povolit přetoky do distribuční sítě", True),
    )),
)

def validate_questionnaire_schema() -> None:
    section_keys: set[str] = set()
    field_keys: set[str] = set()
    for section in QUESTIONNAIRE_SECTIONS:
        if section.key in section_keys:
            raise ValueError(f"duplicate questionnaire section: {section.key}")
        section_keys.add(section.key)
        for field in section.fields:
            if field.key in field_keys:
                raise ValueError(f"duplicate questionnaire field: {field.key}")
            field_keys.add(field.key)
            if field.kind == "select":
                if not field.options or field.default not in field.options:
                    raise ValueError(f"invalid select options/default for {field.key}")
            elif field.options:
                raise ValueError(f"non-select field {field.key} must not define options")
            if field.kind not in {"number", "select", "text", "boolean"}:
                raise ValueError(f"unsupported field kind for {field.key}")

def default_questionnaire_values() -> dict[str, object]:
    return {field.key: field.default for section in QUESTIONNAIRE_SECTIONS for field in section.fields}
