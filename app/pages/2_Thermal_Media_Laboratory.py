"""Material comparison laboratory for packed-bed sensible heat storage."""
import streamlit as st

from eso.sand_battery import ergun_pressure_drop_pa
from eso.thermal_media import (
    THERMAL_MEDIA,
    estimate_idle_loss,
    make_sand_bed_spec,
    sensible_capacity_kwh_th,
    size_packed_bed,
)

st.set_page_config(page_title="Thermal Media Laboratory", layout="wide")
st.title("Laboratoř sypkých tepelných médií")
st.caption(
    "Porovnání písků, hornin a keramických médií. Všechny vestavěné vlastnosti "
    "jsou orientační referenční hodnoty, nikoli certifikované návrhové údaje."
)

keys = list(THERMAL_MEDIA)
labels = {key: THERMAL_MEDIA[key].name_cs for key in keys}
selected = st.multiselect(
    "Materiály k porovnání",
    options=keys,
    default=["quartz_silica", "basalt", "granite", "alumina"],
    format_func=lambda key: labels[key],
)
left, right = st.columns(2)
with left:
    mass = st.number_input("Hmotnost média (kg)", min_value=10.0, value=1000.0, step=100.0)
    cold = st.number_input("Dolní využitelná teplota (°C)", value=40.0, step=10.0)
    hot = st.number_input("Horní teplota (°C)", value=300.0, step=25.0)
    height = st.number_input("Výška naplněného lože (m)", min_value=0.2, value=2.0, step=0.1)
with right:
    void = st.slider("Pórovitost lože", min_value=0.25, max_value=0.50, value=0.40, step=0.01)
    grain_mm = st.number_input("Reprezentativní průměr zrna (mm)", min_value=0.1, value=2.0, step=0.1)
    wall_u = st.number_input("Součinitel prostupu tepla U (W/m²K)", min_value=0.0, value=0.20, step=0.05)
    ambient = st.number_input("Teplota okolí (°C)", value=20.0, step=1.0)

if hot <= cold:
    st.error("Horní teplota musí být vyšší než dolní.")
elif not selected:
    st.info("Vyber alespoň jeden materiál.")
else:
    rows = []
    for key in selected:
        medium = THERMAL_MEDIA[key]
        geometry = size_packed_bed(mass, medium.particle_density_kg_m3, height, void)
        capacity = sensible_capacity_kwh_th(mass, medium.specific_heat_kj_kg_k, cold, hot)
        area = 2 * 3.141592653589793 * (geometry.vessel_inner_diameter_m / 2) * height + 2 * 3.141592653589793 * (geometry.vessel_inner_diameter_m / 2) ** 2
        losses = [
            estimate_idle_loss(mass, medium.specific_heat_kj_kg_k, hot, ambient, hours, wall_u, area)
            for hours in (24, 168, 720)
        ]
        bed = make_sand_bed_spec(
            key, mass_kg=mass, bed_height_m=height,
            particle_diameter_m=grain_mm / 1000, void_fraction=void,
            initial_temperature_c=hot, maximum_solid_temperature_c=max(hot + 1, 500),
        )
        pressure = ergun_pressure_drop_pa(0.05, bed)
        rows.append({
            "Materiál": medium.name_cs,
            "Hustota částic (kg/m³)": medium.particle_density_kg_m3,
            "cp (kJ/kg/K)": medium.specific_heat_kj_kg_k,
            "Vodivost λ (W/m/K)": medium.conductivity_w_m_k,
            "Kapacita (kWh_th)": round(capacity, 2),
            "Objem lože (m³)": round(geometry.packed_volume_m3, 3),
            "Vnitřní průměr (m)": round(geometry.vessel_inner_diameter_m, 3),
            "Ztráta 24 h (kWh_th)": round(losses[0].heat_lost_kwh_th, 2),
            "Ztráta 7 dní (kWh_th)": round(losses[1].heat_lost_kwh_th, 2),
            "Ztráta 30 dní (kWh_th)": round(losses[2].heat_lost_kwh_th, 2),
            "Δp lože při 0,05 kg/s (kPa)": round(pressure / 1000, 3),
        })
    st.subheader("Srovnání při stejné hmotnosti a geometrii")
    st.dataframe(rows, use_container_width=True)
    st.caption(
        "Tlaková ztráta používá Ergunovu rovnici a jediný reprezentativní průměr zrna. "
        "Pro přesné srovnání nastav zrnitost každého materiálu zvlášť a doplň D10/D50/D90."
    )
    st.warning(
        "Kapacita používá konstantní cp. Výpočet ztrát je jednouzlový screening. "
        "Nezahrnuje tepelné mosty, radiální teplotní gradient, potrubí, výměník, "
        "volný prostor, konstrukci nádoby ani teplotní závislost vlastností."
    )

st.divider()
st.subheader("Ekonomické vstupy – připraveno pro navazující výpočet")
st.write(
    "Cena materiálu se zadává podle konkrétního dodavatele a dopravy. "
    "Nesmíme zaměňovat cenu surového písku s cenou kompletního akumulačního zařízení."
)

st.divider()
st.subheader("Ekonomické vyhodnocení zvoleného návrhu")
from eso.thermal_media import evaluate_storage_economics

e1, e2, e3 = st.columns(3)
with e1:
    price_kg = st.number_input("Cena média (Kč/kg)", min_value=0.0, value=1.5, step=0.5)
    vessel_cost = st.number_input("Nádoba + izolace (Kč)", min_value=0.0, value=50000.0, step=5000.0)
with e2:
    heater_cost = st.number_input("Ohřívač + výměník (Kč)", min_value=0.0, value=25000.0, step=2500.0)
    lifetime = st.number_input("Životnost (roky)", min_value=1, value=20, step=1)
with e3:
    discount = st.number_input("Diskontní sazba", min_value=0.0, max_value=0.99, value=0.05, step=0.01)
    maintenance = st.number_input("Roční servis (Kč/rok)", min_value=0.0, value=1000.0, step=250.0)

e4, e5, e6 = st.columns(3)
with e4:
    fan_energy = st.number_input("Elektřina ventilátoru (kWh/rok)", min_value=0.0, value=500.0, step=50.0)
with e5:
    electricity_price = st.number_input("Cena elektřiny (Kč/kWh)", min_value=0.0, value=5.0, step=0.5)
with e6:
    useful_heat = st.number_input("Užitečně dodané teplo (kWh_th/rok)", min_value=0.1, value=5000.0, step=250.0)

if st.button("Vyhodnotit ekonomiku"):
    try:
        result = evaluate_storage_economics(
            mass_kg=mass, material_price_per_kg=price_kg,
            vessel_insulation_capex=vessel_cost,
            heater_exchanger_capex=heater_cost,
            lifetime_years=int(lifetime), discount_rate=discount,
            annual_maintenance_cost=maintenance,
            annual_fan_electricity_kwh=fan_energy,
            electricity_price_per_kwh=electricity_price,
            annual_useful_heat_kwh_th=useful_heat,
        )
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("CAPEX celkem", f"{result.total_capex:,.0f} Kč")
        k2.metric("Roční CAPEX", f"{result.annualized_capex:,.0f} Kč")
        k3.metric("Roční OPEX", f"{result.annual_opex:,.0f} Kč")
        k4.metric("Náklad na teplo", f"{result.levelized_heat_cost_per_kwh:,.2f} Kč/kWh_th")
        st.caption(
            "Orientační LCOH: zahrnuje zadaný materiál, nádobu, izolaci, ohřívač, "
            "výměník, servis a ventilátor. Nezahrnuje cenu elektřiny pro nabíjení, "
            "DPH, financování, dotace ani navazující distribuci."
        )
    except ValueError as exc:
        st.error(f"Ekonomiku nelze vypočítat: {exc}")
