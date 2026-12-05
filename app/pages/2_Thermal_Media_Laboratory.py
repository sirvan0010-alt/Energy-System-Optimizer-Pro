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
st.markdown(
    "Detailní výpočet CAPEX, anualizace, OPEX, ventilátoru a nákladu na "
    "užitečně dodanou kWh je dostupný v modulu eso.thermal_media. "
    "Do další iterace doplníme plný formulář a chronologické propojení s dispatch modelem."
)
