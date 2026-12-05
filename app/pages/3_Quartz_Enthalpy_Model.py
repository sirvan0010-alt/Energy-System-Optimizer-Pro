"""Traceable variable-cp quartz enthalpy packed-bed model laboratory."""

import streamlit as st

from eso.enthalpy import (
    NIST_SOURCE,
    nist_quartz_data,
    quartz_specific_heat_j_kg_k,
    quartz_data_provenance,
)
from eso.sand_battery import SandBedSpec, simulate_sand_bed

st.set_page_config(page_title="Quartz Enthalpy Model", layout="wide")
st.title("Fyzikální model pískové baterie – entalpický výpočet")
st.caption(
    "Porovnání původního konstantního cp s teplotně závislým entalpickým modelem "
    "referenčního křemene. NIST data nejsou certifikátem konkrétního komerčního písku."
)

st.subheader("1. Materiálová data a jejich původ")
st.markdown(
    "**Měřená referenční data:** NIST SRD 30, vzorek NBS SRM 1654 (α-křemen), "
    "kalorimetrie. **Odhad mimo tabulkový rozsah:** NIST-JANAF Shomate baseline. "
    "**Předpoklad:** reprezentativnost čistého křemene pro konkrétní křemičitý písek."
)
data = nist_quartz_data()
chart = [
    {
        "Teplota (°C)": round(row.temperature_k - 273.15, 2),
        "cp (J/kg/K)": row.specific_heat_j_kg_k,
    }
    for row in data
]
st.line_chart(chart, x="Teplota (°C)", y="cp (J/kg/K)")
st.caption(NIST_SOURCE)
st.markdown(
    "[NIST – původní numerická data a metodika](https://srdata.nist.gov/CeramicDataPortal/Scd/Z00778) · "
    "[NREL – DSC měření silica sand typu 460 a křemenná křivka](https://www.nrel.gov/docs/fy23osti/84728.pdf)"
)

probe_temp = st.slider("Teplota pro kontrolu cp (°C)", min_value=20, max_value=700, value=300)
st.metric("cp referenčního křemene", f"{quartz_specific_heat_j_kg_k(probe_temp):,.0f} J/kg/K")\nst.caption(f"Datový status v tomto bodě: {quartz_data_provenance(probe_temp)}")

st.divider()
st.subheader("2. Simulace lože – nabíjení, odstávka a vybíjení")
left, right = st.columns(2)
with left:
    model = st.radio(
        "Výpočetní režim",
        options=["constant", "quartz_nist"],
        format_func=lambda value: (
            "Původní konstantní cp (regresní reference)"
            if value == "constant"
            else "Proměnné cp(T) + entalpie (NIST quartz proxy)"
        ),
    )
    mass = st.number_input("Hmotnost písku (kg)", min_value=10.0, value=500.0, step=50.0)
    height = st.number_input("Výška lože (m)", min_value=0.2, value=2.0, step=0.1)
    nodes = st.number_input("Počet axiálních uzlů", min_value=2, max_value=100, value=20)
    grain_mm = st.number_input("Průměr zrna (mm)", min_value=0.1, value=0.6, step=0.1)
with right:
    initial = st.number_input("Počáteční teplota písku (°C)", value=80.0, step=10.0)
    max_temp = st.number_input("Maximální povolená teplota (°C)", min_value=100.0, max_value=1300.0, value=650.0, step=25.0)
    charge_air = st.number_input("Teplota nabíjecího vzduchu (°C)", value=700.0, step=25.0)
    discharge_air = st.number_input("Teplota přiváděného vzduchu při vybíjení (°C)", value=30.0, step=5.0)

flow_col, loss_col, time_col = st.columns(3)
with flow_col:
    charge_flow = st.number_input("Průtok při nabíjení (kg/s)", min_value=0.001, value=0.05, step=0.01, format="%.3f")
    discharge_flow = st.number_input("Průtok při vybíjení (kg/s)", min_value=0.001, value=0.05, step=0.01, format="%.3f")
with loss_col:
    wall_u = st.number_input("U nádoby (W/m²K)", min_value=0.0, value=0.2, step=0.05)
    ambient = st.number_input("Teplota okolí (°C)", value=20.0, step=1.0)
with time_col:
    timestep = st.number_input("Délka kroku (h)", min_value=0.001, value=0.25, step=0.05, format="%.3f")
    charge_hours = st.number_input("Délka nabíjení (h)", min_value=0.0, value=4.0, step=0.5)
    idle_hours = st.number_input("Délka odstávky (h)", min_value=0.0, value=2.0, step=0.5)
    discharge_hours = st.number_input("Délka vybíjení (h)", min_value=0.0, value=4.0, step=0.5)

if st.button("Spustit fyzikální simulaci", type="primary"):
    try:
        if charge_hours + idle_hours + discharge_hours <= 0:
            raise ValueError("Zadej alespoň jeden časový interval.")
        if initial > max_temp:
            raise ValueError("Počáteční teplota překračuje maximální povolenou teplotu.")
        spec = SandBedSpec(
            sand_mass_kg=mass,
            bed_height_m=height,
            particle_diameter_m=grain_mm / 1000,
            initial_temperature_c=initial,
            maximum_solid_temperature_c=max_temp,
            wall_u_value_w_m2_k=wall_u,
            ambient_temperature_c=ambient,
            node_count=int(nodes),
            specific_heat_model=model,
        )
        count_charge = round(charge_hours / timestep)
        count_idle = round(idle_hours / timestep)
        count_discharge = round(discharge_hours / timestep)
        inlet = (
            [charge_air] * count_charge
            + [ambient] * count_idle
            + [discharge_air] * count_discharge
        )
        flow = (
            [charge_flow] * count_charge
            + [0.0] * count_idle
            + [discharge_flow] * count_discharge
        )
        directions = [1] * count_charge + [1] * count_idle + [-1] * count_discharge
        result = simulate_sand_bed(
            inlet, flow, spec, timestep_hours=timestep,
            ambient_temperature_c=[ambient] * len(inlet),
            flow_direction=directions,
        )
        a, b, c, d = st.columns(4)
        a.metric("Změna uložené energie", f"{sum(x.storage_change_kwh_th for x in result.steps):,.2f} kWh_th")
        b.metric("Tepelná bilance vzduchu", f"{result.total_air_heat_to_solid_kwh_th:,.2f} kWh_th")
        c.metric("Ztráty stěnou", f"{result.total_wall_loss_kwh_th:,.2f} kWh_th")
        d.metric("Max. chyba bilance", f"{result.max_abs_energy_balance_residual_kwh:.3e} kWh")
        st.line_chart(
            [
                {"Čas (h)": (index + 1) * timestep, "Průměrná teplota lože (°C)": sum(step.solid_temperatures_c) / len(step.solid_temperatures_c),
                 "Nejteplejší uzel (°C)": max(step.solid_temperatures_c),
                 "Nejchladnější uzel (°C)": min(step.solid_temperatures_c)}
                for index, step in enumerate(result.steps)
            ],
            x="Čas (h)",
        )
        st.dataframe(
            [
                {"Čas (h)": round((i + 1) * timestep, 3),
                 "T výstupu vzduchu (°C)": round(step.air_outlet_temperature_c, 2),
                 "E uložená (kWh_th)": round(step.stored_energy_kwh_th, 4),
                 "ΔE (kWh_th)": round(step.storage_change_kwh_th, 5),
                 "Ztráta stěnou (kWh_th)": round(step.wall_loss_kwh_th, 5),
                 "Zbytek bilance (kWh)": step.energy_balance_residual_kwh,
                 "Stav": step.status}
                for i, step in enumerate(result.steps)
            ],
            use_container_width=True,
        )
        if result.warnings:
            for warning in result.warnings:
                st.warning(warning)
        st.success(f"Dokončeno v režimu: {model}")
    except (ValueError, OverflowError) as exc:
        st.error(f"Simulaci nelze provést: {exc}")

st.warning(
    "Model je 1D redukovaný Schumannův screening s kvazistacionárním vzduchem. "
    "Neřeší radiální vedení, záření, lokální kanálování, vlhkost, rozpad zrn ani "
    "mechaniku nádoby. Pro skutečný návrh je nutné měření konkrétního písku a validace."
)
