import streamlit as st
from eso.config import ProjectConfig, TechnologySelection, AutomationSelection
from eso.analysis import analyze_project

st.set_page_config(page_title="Energy System Optimizer Pro", page_icon="⚡", layout="wide")
st.title("Energy System Optimizer Pro")
st.caption("Vendor-neutral preliminary design configurator · early prototype")

st.info("Každý projekt má vlastní výběr technologií. Volba „Automaticky“ dovolí optimalizátoru technologii zvažovat; „Vyloučit“ ji z návrhu odstraní.")

with st.sidebar:
    st.header("Projekt")
    project_name = st.text_input("Název projektu", "Můj energetický projekt")
    building = st.selectbox("Typ objektu", ["Rodinný dům", "Chata", "Firma / dílna", "Ostrovní systém"])
    country = st.text_input("Země (ISO kód)", "CZ")
    st.header("Spotřeby")
    electricity = st.number_input("Roční spotřeba elektřiny (kWh)", min_value=0.0, value=5000.0, step=250.0)
    heating = st.number_input("Roční potřeba tepla na vytápění (kWh)", min_value=0.0, value=10000.0, step=500.0)
    dhw = st.number_input("Roční potřeba tepla na TUV (kWh)", min_value=0.0, value=2500.0, step=250.0)
    ev_km = st.number_input("Roční nájezd elektromobilu (km)", min_value=0.0, value=12000.0, step=1000.0)
    roof = st.number_input("Využitelná plocha střechy pro FVE (m²)", min_value=0.0, value=60.0, step=5.0)
    target = st.slider("Cílová soběstačnost (%)", 0, 100, 60, 5)
    budget = st.number_input("Investiční rozpočet (EUR, 0 = bez limitu)", min_value=0, value=0, step=1000)

st.header("Výběr technologií")
st.caption("Výběr je nezávislý pro každou domácnost. Technologie lze povolit, zakázat nebo nechat na automatickém posouzení.")
options = ["Automaticky posoudit", "Zahrnout / požaduji", "Vyloučit"]
mapping = {"Automaticky posoudit": "auto", "Zahrnout / požaduji": "enabled", "Vyloučit": "disabled"}
technology_labels = {
    "Fotovoltaika": "pv", "Větrná elektrárna": "wind", "Tepelné čerpadlo": "heat_pump",
    "Elektrochemická baterie (LFP/Li-ion)": "electric_battery",
    "Vodní akumulační nádrž": "hot_water_storage", "Písková / vysokoteplotní akumulace": "sand_storage",
    "Chytré nabíjení elektromobilu": "ev_smart_charging", "V2H / V2G": "v2h",
    "Biomasa jako záložní zdroj": "biomass_backup", "Mikrovodní zdroj": "micro_hydro",
    "Vodíkové úložiště": "hydrogen",
}
cols = st.columns(2)
selections = {}
for i, (label, key) in enumerate(technology_labels.items()):
    with cols[i % 2]:
        selected = st.selectbox(label, options, key=f"tech_{key}")
        selections[key] = mapping[selected]

st.header("Automatizace a řízení")
automation_label = st.selectbox("Preferovaná platforma", [
    "Doporučit podle projektu", "Loxone", "Siemens LOGO! / S7 PLC",
    "Home Assistant", "Jiné PLC / vlastní EMS", "Bez centrální automatizace"
])
automation_map = {
    "Doporučit podle projektu": "recommend", "Loxone": "loxone",
    "Siemens LOGO! / S7 PLC": "siemens_logo_s7", "Home Assistant": "home_assistant",
    "Jiné PLC / vlastní EMS": "custom", "Bez centrální automatizace": "none",
}
protocols = st.multiselect("Komunikační rozhraní", ["Modbus TCP", "Modbus RTU", "MQTT", "REST API", "Digitální/analogové I/O"], default=["Modbus TCP", "MQTT"])

if st.button("Vyhodnotit konfiguraci", type="primary", use_container_width=True):
    tech = TechnologySelection(**selections)
    auto = AutomationSelection(platform=automation_map[automation_label], protocols=protocols)
    config = ProjectConfig(
        name=project_name, building_type=building, country=country,
        annual_electricity_kwh=electricity, annual_heating_demand_kwh=heating,
        annual_dhw_kwh=dhw, ev_annual_km=ev_km, roof_pv_area_m2=roof,
        target_self_sufficiency_pct=float(target), budget_eur=float(budget) if budget else None,
        technologies=tech, automation=auto,
    )
    try:
        result = analyze_project(config)
        st.subheader("První orientační výsledek")
        a, b, c = st.columns(3)
        a.metric("Odhadovaný výkon FVE", f"{result['pv_capacity_kwp']} kWp")
        b.metric("Roční výroba FVE", f"{result['pv_generation_kwh']:,.0f} kWh")
        c.metric("Orientační soběstačnost", f"{result['screening_self_sufficiency_pct']} %")
        st.write("**Roční bilance (zjednodušený screening)**")
        st.json({k: result[k] for k in [
            "annual_electricity_demand_kwh", "ev_demand_kwh", "heat_pump_electricity_kwh",
            "annual_grid_import_screening_kwh", "annual_surplus_screening_kwh"
        ]})
        st.write("**Modelované položky**")
        st.dataframe(result["technology_estimates"], use_container_width=True)
        st.write("**Automatizační zadání**")
        st.json(result["automation"])
        st.warning("Omezení prototypu")
        for warning in result["warnings"]:
            st.write(f"- {warning}")
    except ValueError as exc:
        st.error(str(exc))
else:
    st.write("Vyplň parametry, zvol technologie pro tento konkrétní projekt a spusť orientační vyhodnocení.")
    st.caption("Další etapy doplní hodinovou simulaci, katalog skutečných zařízení, ekonomickou optimalizaci a návrh automatizačních bodů.")
