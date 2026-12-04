"""Interactive first-pass storage laboratory for thermal and electrical storage."""

import streamlit as st

from eso.advanced_storage import (
    CHEMISTRY_PRESETS,
    WaterTank,
    chemistry_preset,
    simulate_water_tank,
    size_sand_geometry,
    size_water_tank,
)

st.set_page_config(page_title="Storage Laboratory | Energy System Optimizer", layout="wide")
st.title("Laboratoř akumulace energie")
st.caption(
    "Pracovní kalkulačka pro porovnání elektrické baterie, vodní nádrže a pískové "
    "tepelné akumulace. Výsledky jsou orientační, nikoliv certifikovaný návrh."
)

tab_water, tab_sand, tab_battery = st.tabs(
    ["Vodní tepelná nádrž", "Písková akumulace", "Elektrochemické baterie"]
)

with tab_water:
    st.subheader("Dimenzování a hodinová simulace vodní nádrže")
    st.write(
        "Zadej požadovanou využitelnou tepelnou energii a teplotní rozsah. "
        "Program vypočítá ideální objem vody a následně simuluje zadaný hodinový profil."
    )
    left, right = st.columns(2)
    with left:
        required_heat = st.number_input(
            "Požadovaná využitelná energie (kWh_th)",
            min_value=0.1, value=10.0, step=1.0, key="water_energy",
        )
        min_temp = st.number_input(
            "Minimální teplota nádrže (°C)", min_value=5.0, max_value=90.0,
            value=35.0, step=1.0,
        )
        max_temp = st.number_input(
            "Maximální teplota nádrže (°C)", min_value=10.0, max_value=99.0,
            value=75.0, step=1.0,
        )
        ambient = st.number_input(
            "Teplota okolí (°C)", min_value=-30.0, max_value=50.0, value=20.0,
        )
    with right:
        heater_power = st.number_input(
            "Maximální tepelný výkon ohřevu (kW_th)",
            min_value=0.0, value=6.0, step=0.5,
        )
        exchanger_power = st.number_input(
            "Maximální výkon výměníku (kW_th)",
            min_value=0.0, value=6.0, step=0.5,
        )
        standing_loss = st.number_input(
            "Tepelná ztráta nádrže (W/K)",
            min_value=0.0, value=2.0, step=0.1,
        )
        initial_temp = st.number_input(
            "Počáteční teplota (°C)", min_value=5.0, max_value=99.0,
            value=35.0, step=1.0,
        )

    delta_temp = max_temp - min_temp
    if delta_temp <= 0:
        st.error("Maximální teplota musí být vyšší než minimální teplota.")
    elif not min_temp <= initial_temp <= max_temp:
        st.error("Počáteční teplota musí ležet v provozním rozsahu nádrže.")
    else:
        sizing = size_water_tank(
            required_heat, usable_delta_temperature_k=delta_temp,
        )
        m1, m2, m3 = st.columns(3)
        m1.metric("Ideální objem vody", f"{sizing.volume_litres:,.0f} l")
        m2.metric("Hmotnost vody", f"{sizing.water_mass_kg:,.0f} kg")
        m3.metric("Teplotní rozsah", f"{delta_temp:.1f} K")

        st.divider()
        st.markdown("**Hodinové profily – zadej hodnoty oddělené čárkou nebo středníkem.**")
        st.caption(
            "Ohřev je tepelný výkon v kW_th, odběr je tepelná energie v kWh_th "
            "za daný krok. Oba profily musí mít stejný počet hodnot."
        )
        default_charge = "0,0,0,0,0,0,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0"
        default_demand = "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0.4,0.4,0.4,0.4,0.4,0,0,0"
        charge_text = st.text_area(
            "Tepelný výkon nabíjení (kW_th, hodinové kroky)",
            value=default_charge, height=90,
        )
        demand_text = st.text_area(
            "Tepelný odběr (kWh_th za hodinu)",
            value=default_demand, height=90,
        )

        def parse_profile(raw: str) -> list[float]:
            return [float(part.strip().replace(",", "."))
                    for part in raw.replace(";", " ").split()]

        # Accept comma-separated decimal values while also allowing semicolon separators.
        def parse_values(raw: str) -> list[float]:
            normalized = raw.replace(";", " ").replace("\n", " ")
            return [float(value.strip()) for value in normalized.split(",") if value.strip()]

        if st.button("Spustit simulaci vodní nádrže", type="primary"):
            try:
                charge = parse_values(charge_text)
                demand = parse_values(demand_text)
                if len(charge) != len(demand) or not charge:
                    raise ValueError("Profily musí mít stejný, nenulový počet hodinových hodnot.")
                if not min_temp <= initial_temp <= max_temp:
                    raise ValueError("Počáteční teplota je mimo provozní rozsah.")
                tank = WaterTank(
                    volume_litres=sizing.volume_litres,
                    minimum_temperature_c=min_temp,
                    maximum_temperature_c=max_temp,
                    ambient_temperature_c=ambient,
                    standing_loss_w_per_k=standing_loss,
                    heater_power_kw=heater_power,
                    heat_exchanger_power_kw=exchanger_power,
                    initial_temperature_c=initial_temp,
                )
                result = simulate_water_tank(charge, demand, tank)
                a, b, c, d = st.columns(4)
                a.metric("Dodané teplo", f"{result.total_delivered_kwh_th:.2f} kWh")
                b.metric("Nedodané teplo", f"{result.total_unmet_heat_kwh_th:.2f} kWh")
                c.metric("Tepelné ztráty", f"{result.total_losses_kwh_th:.2f} kWh")
                d.metric("Konečná teplota", f"{result.final_temperature_c:.1f} °C")
                chart = [
                    {"Hodina": index + 1, "Teplota nádrže (°C)": hour.temperature_c}
                    for index, hour in enumerate(result.hours)
                ]
                st.line_chart(chart, x="Hodina", y="Teplota nádrže (°C)")
                st.dataframe(
                    [
                        {
                            "Hodina": index + 1,
                            "Teplota (°C)": round(hour.temperature_c, 2),
                            "Uloženo (kWh_th)": round(hour.stored_energy_kwh_th, 3),
                            "Nabito (kWh_th)": round(hour.charged_kwh_th, 3),
                            "Dodáno (kWh_th)": round(hour.delivered_kwh_th, 3),
                            "Ztráty (kWh_th)": round(hour.standing_loss_kwh_th, 3),
                            "Nedodáno (kWh_th)": round(hour.unmet_heat_kwh_th, 3),
                        }
                        for index, hour in enumerate(result.hours)
                    ],
                    use_container_width=True,
                )
            except (ValueError, OverflowError) as exc:
                st.error(f"Simulaci nelze provést: {exc}")

    st.info(
        "Model je jednouzlový: zatím nepočítá stratifikaci, míchání, potrubí, "
        "hydrauliku ani hygienický režim. Elektrický příkon a účinnost zdroje "
        "tepla je nutné doplnit v navazující verzi."
    )

with tab_sand:
    st.subheader("Písková tepelná akumulace")
    st.write(
        "Výpočet využívá citelné teplo písku: hmotnost × měrná tepelná kapacita × "
        "využitelný teplotní rozdíl. Nejde o baterii na přímé ukládání elektřiny."
    )
    c1, c2 = st.columns(2)
    with c1:
        sand_energy = st.number_input(
            "Požadovaná tepelná kapacita (kWh_th)", min_value=0.1,
            value=100.0, step=5.0,
        )
        sand_delta = st.number_input(
            "Využitelný teplotní rozdíl (K)", min_value=1.0,
            value=500.0, step=25.0,
        )
        sand_height = st.number_input(
            "Výška válcové nádoby (m)", min_value=0.2,
            value=3.0, step=0.1,
        )
    with c2:
        sand_density = st.number_input(
            "Objemová hmotnost písku (kg/m³)", min_value=500.0,
            value=1600.0, step=50.0,
        )
        sand_cp = st.number_input(
            "Měrná tepelná kapacita (kJ/kg/K)", min_value=0.1,
            value=0.84, step=0.01, format="%.2f",
        )
    if st.button("Vypočítat pískovou akumulaci"):
        try:
            sand = size_sand_geometry(
                sand_energy,
                density_kg_m3=sand_density,
                specific_heat_kj_kg_k=sand_cp,
                delta_temperature_k=sand_delta,
                cylinder_height_m=sand_height,
            )
            a, b, c, d = st.columns(4)
            a.metric("Hmotnost písku", f"{sand.mass_kg:,.0f} kg")
            b.metric("Objem písku", f"{sand.volume_m3:.2f} m³")
            c.metric("Průměr válce", f"{sand.cylinder_diameter_m:.2f} m")
            d.metric("Ideální kapacita", f"{sand.ideal_capacity_kwh_th:.1f} kWh_th")
            st.warning(
                "Rozměry nezahrnují izolaci, konstrukci, volný prostor, topné těleso "
                "ani výměník. Skutečná využitelná energie a tepelné ztráty budou jiné."
            )
        except ValueError as exc:
            st.error(str(exc))

with tab_battery:
    st.subheader("Přehled chemických předvoleb baterií")
    st.write(
        "Hodnoty jsou orientační screeningové předvolby, nikoliv garantované "
        "parametry výrobků nebo záruky životnosti."
    )
    rows = []
    for key, preset in CHEMISTRY_PRESETS.items():
        rows.append(
            {
                "Chemie / konstrukce": preset.name,
                "Orientační účinnost cyklu": f"{preset.round_trip_efficiency:.0%}",
                "Min. SOC": f"{preset.min_soc:.0%}",
                "Max. SOC": f"{preset.max_soc:.0%}",
                "Orientační cykly": preset.indicative_cycle_life,
                "Kalendářní limit (roky)": preset.indicative_calendar_life_years,
                "Poznámka": preset.note,
            }
        )
    st.dataframe(rows, use_container_width=True)
    st.caption(
        "Li-polymer označuje konstrukci článku, nikoliv jednoznačnou chemii katody. "
        "Při reálném návrhu použij data konkrétního výrobce."
    )
