"""Honest implementation/readiness register for project technologies.

This registry prevents the UI from implying that an available component model
is already wired into the annual or hourly whole-house optimizer.
"""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class TechnologyReadiness:
    key: str
    name_cs: str
    status: str
    model_available: bool
    connected_to_project_screening: bool
    scope_cs: str
    missing_data_or_work_cs: str


_TECHNOLOGIES = (
    TechnologyReadiness(
        "pv", "Fotovoltaika", "screening_connected", True, True,
        "Základní roční screening v projektovém přehledu; samostatný PV model podporuje časové řady a pvlib.",
        "Pro přesný návrh: potvrzená poloha, orientace, sklon, stínění, konkrétní moduly a střídač.",
    ),
    TechnologyReadiness(
        "wind", "Větrná elektrárna", "model_available_not_integrated", True, False,
        "Chronologický model vyhodnotí výrobu z dodané výkonové křivky turbíny a časové řady větru.",
        "Chybí katalog ověřených turbín a místní hodinová data větru ve výšce náboje.",
    ),
    TechnologyReadiness(
        "heat_pump", "Tepelné čerpadlo", "screening_connected", True, True,
        "Roční screening používá zjednodušený odhad; samostatný model umí provoz s COP mapou.",
        "Pro dimenzování je nutná tepelná ztráta, teplotní režim a výkonová/COP mapa konkrétního zařízení.",
    ),
    TechnologyReadiness(
        "electric_battery", "Elektrická baterie", "model_available_not_integrated", True, False,
        "Existuje chronologický SOC model a samostatný parametrizovaný model degradace.",
        "Chybí konkrétní bateriové datasheety, mapy výkonu/účinnosti a propojení do hybridního dispečinku.",
    ),
    TechnologyReadiness(
        "hot_water_storage", "Vodní akumulace", "model_available_not_integrated", True, False,
        "Existuje jednozónový model akumulační nádrže.",
        "Chybí stratifikace, konkrétní nádrž, výměník a vazba do celoročního dispečinku.",
    ),
    TechnologyReadiness(
        "sand_storage", "Písková baterie", "preliminary_model", True, False,
        "Existuje automatický screeningový návrh a podrobnější 1D lože, ventilátor a výměník.",
        "Chybí laboratorní data konkrétní šarže, reálné křivky zařízení a experimentální validace.",
    ),
    TechnologyReadiness(
        "pcm_storage", "Akumulace PCM", "missing_model", False, False,
        "V této verzi není k dispozici ověřený fyzikální návrhový model PCM.",
        "Je nutný materiálový katalog entalpie, teplotního rozsahu, cyklování a přenosu tepla.",
    ),
    TechnologyReadiness(
        "ev_smart_charging", "Elektromobil", "partial_model", True, False,
        "Zatím se počítá pouze roční spotřeba z nájezdu a měrné spotřeby.",
        "Chybí hodinový profil parkování, SOC, nabíjecí limity a integrace nabíječky.",
    ),
    TechnologyReadiness(
        "micro_hydro", "Mikrovodní zdroj", "missing_model", False, False,
        "Zatím není připojen výpočtový model mikrovodní elektrárny.",
        "Je nutné doplnit průtokový profil, spád, účinnost soustrojí a právní/ekologická omezení.",
    ),
    TechnologyReadiness(
        "thermal_generation", "Elektrický a LPG zdroj tepla", "model_available_not_integrated", True, False,
        "Existují samostatné modely elektrického kotle a LPG kotle.",
        "Chybí napojení do společného projektového návrháře, ceny paliv a parametry konkrétních zařízení.",
    ),
    TechnologyReadiness(
        "automation", "Automatizace a řízení domu", "architecture_only", False, False,
        "Zatím se eviduje platforma a komunikační preference; negeneruje se bezpečný PLC program.",
        "Chybí mapování konkrétních zařízení, I/O, sekvence, bezpečnostní analýza a integrační testy.",
    ),
)


def technology_readiness() -> tuple[TechnologyReadiness, ...]:
    """Return immutable, human-readable readiness information."""
    return _TECHNOLOGIES


def technology_readiness_records() -> list[dict[str, object]]:
    return [asdict(item) for item in _TECHNOLOGIES]
