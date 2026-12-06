"""Czech homeowner questionnaire and automatic preliminary sand-battery sizing."""
import math

import streamlit as st

from eso.sand_autodesign import SandAutoDesignInput, design_sand_battery

st.set_page_config(page_title="Automatický návrh pískové baterie", page_icon="♨️", layout="wide")
st.title("Automatický návrh pískové baterie")
st.caption("Zadejte jen základní informace. Technické parametry materiálu, lože a geometrie dopočítá program.")

with st.form("sand_battery_auto_design"):
    st.subheader("1. K čemu chcete baterii používat?")
    app_label = st.radio("Účel", ["Vytápění domu", "Ohřev teplé vody", "Vytápění + teplá voda"], horizontal=True)
    application = {"Vytápění domu": "heating", "Ohřev teplé vody": "dhw", "Vytápění + teplá voda": "both"}[app_label]

    st.subheader("2. Jaká je přibližná roční potřeba tepla?")
    left, right = st.columns(2)
    with left:
        heating = st.number_input("Teplo na vytápění (kWh/rok)", min_value=0.0, value=12000.0, step=500.0)
    with right:
        dhw = st.number_input("Teplo na teplou vodu (kWh/rok)", min_value=0.0, value=2500.0, step=250.0)

    st.subheader("3. Odkud se bude baterie nabíjet?")
    source_label = st.radio("Zdroj energie", ["Fotovoltaika", "Elektřina ze sítě / nízký tarif", "FVE + síť", "Jiný zdroj tepla"], horizontal=True)
    source = {"Fotovoltaika": "pv", "Elektřina ze sítě / nízký tarif": "grid", "FVE + síť": "both", "Jiný zdroj tepla": "other"}[source_label]
    charge_power = st.number_input(
        "Přibližný dostupný nabíjecí výkon (kW)", min_value=0.0, value=8.0, step=0.5,
        help="Například přebytky FVE nebo výkon zdroje. Přesné dimenzování topných těles doplní další etapa."
    )

    st.subheader("4. Jak dlouho má baterie pokrýt spotřebu tepla?")
    autonomy = st.select_slider("Požadovaná autonomie", options=[0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 7.0], value=1.0, format_func=lambda value: f"{value:g} dne")

    st.subheader("5. Jakou variantu upřednostňujete?")
    preference_label = st.radio("Preference", ["Ekonomická varianta", "Kompromisní varianta", "Energeticky výhodná varianta"], index=1, horizontal=True)
    preference = {"Ekonomická varianta": "economical", "Kompromisní varianta": "balanced", "Energeticky výhodná varianta": "energy_efficiency"}[preference_label]

    st.subheader("6. Materiál")
    material_label = st.selectbox("Výběr materiálu", [
        "Automaticky vybrat vhodný materiál",
        "Křemičitý filtrační písek 0,4–0,8 mm",
        "Hrubší křemičitý písek 0,8–2 mm",
        "Křemičitý granulát 2–5 mm",
    ])
    material = {
        "Automaticky vybrat vhodný materiál": "automatic",
        "Křemičitý filtrační písek 0,4–0,8 mm": "pool_filter_0_4_0_8",
        "Hrubší křemičitý písek 0,8–2 mm": "coarse_silica_0_8_2",
        "Křemičitý granulát 2–5 mm": "silica_grit_2_5",
    }[material_label]
    st.subheader("7. Jak chcete teplo předávat do domu?")
    delivery_label = st.radio(
        "Způsob předávání tepla",
        ["Přes výměník přímo do topného systému", "Přes akumulační nádrž", "Porovnat obě varianty"],
        horizontal=True,
    )
    delivery = {
        "Přes výměník přímo do topného systému": "house",
        "Přes akumulační nádrž": "buffer",
        "Porovnat obě varianty": "compare",
    }[delivery_label]
    submitted = st.form_submit_button("Automaticky navrhnout pískovou baterii", type="primary", use_container_width=True)

if submitted:
    try:
        result = design_sand_battery(SandAutoDesignInput(
            application=application,
            annual_heat_demand_kwh=heating,
            annual_dhw_demand_kwh=dhw,
            charging_source=source,
            available_charge_power_kw=charge_power,
            autonomy_days=autonomy,
            material_key=material,
            sizing_preference=preference,
            heat_delivery=delivery,
        ))
        chosen = result.selected_variant
        st.divider()
        st.header("Výsledek automatického předběžného návrhu")
        st.caption(f"Průměrná denní potřeba: {result.daily_heat_demand_kwh_th:,.1f} kWh tepla")
        cols = st.columns(4)
        cols[0].metric("Cílové dodané teplo", f"{chosen.target_delivered_heat_kwh_th:,.1f} kWh")
        cols[1].metric("Navržená kapacita", f"{chosen.nominal_capacity_kwh_th:,.1f} kWh")
        cols[2].metric("Hmotnost písku", f"{chosen.sand_mass_kg:,.0f} kg")
        cols[3].metric("Objem lože", f"{chosen.sand_volume_m3:,.1f} m³")
        left, right = st.columns(2)
        with left:
            st.subheader("Orientační geometrie")
            st.write(f"- Výška lože: **{chosen.cylinder_height_m:.2f} m**")
            st.write(f"- Průměr lože: **{chosen.cylinder_diameter_m:.2f} m**")
            st.write(f"- Povrch lože: **{chosen.estimated_surface_area_m2:.1f} m²**")
        with right:
            st.subheader("Provozní odhad")
            st.write(f"- Tepelná ztráta: **{chosen.estimated_standing_loss_kw:.2f} kW**")
            if math.isfinite(chosen.estimated_charge_time_hours):
                st.write(f"- Ideální doba nabíjení: **{chosen.estimated_charge_time_hours:.1f} h**")
            else:
                st.write("- Dobu nabíjení nelze určit bez nabíjecího výkonu.")
        st.subheader("Porovnání tří návrhových variant")
        st.caption("Energeticky výhodná varianta má větší kapacitu a nižší relativní ztráty na jednotku uložené energie; nejde o tvrzení, že má vyšší účinnost přeměny.")
        st.dataframe([{
            "Varianta": item.name,
            "Autonomie (dny)": round(item.autonomy_days, 2),
            "Kapacita (kWh tepla)": round(item.nominal_capacity_kwh_th, 1),
            "Písek (t)": round(item.sand_mass_kg / 1000, 2),
            "Objem (m³)": round(item.sand_volume_m3, 2),
            "Průměr (m)": round(item.cylinder_diameter_m, 2),
            "Výška (m)": round(item.cylinder_height_m, 2),
            "Nabíjení (h)": round(item.estimated_charge_time_hours, 1) if math.isfinite(item.estimated_charge_time_hours) else None,
        } for item in result.variants], use_container_width=True)
        st.subheader("Použité předpoklady")
        for assumption in result.assumptions:
            st.write(f"- {assumption}")
        for warning in chosen.warnings:
            st.warning(warning)
        st.info("Jde o automatický screeningový návrh, nikoli stavební, tlakový, požární ani certifikovaný projekt.")
    except ValueError as exc:
        st.error(f"Návrh nelze vypočítat: {exc}")
else:
    st.info("Nemusíte zadávat zrnitost, tepelnou kapacitu, hustotu, pórovitost, součinitele přestupu tepla ani rozměry. Program je doplní automaticky a uvede kvalitu použitých dat.")
