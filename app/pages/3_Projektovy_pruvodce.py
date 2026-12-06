"""Unified Czech project wizard for every ESO technology family."""
import json

import streamlit as st

from eso.analysis import analyze_project
from eso.questionnaire import QUESTIONNAIRE_SECTIONS, default_questionnaire_values
from eso.questionnaire_adapter import (
    build_project_envelope,
    build_sand_battery_design_input,
    validate_questionnaire_values,
)
from eso.sand_autodesign import design_sand_battery
from eso.technology_readiness import technology_readiness_records

st.set_page_config(page_title="Průvodce návrhem energetického systému", page_icon="⚡", layout="wide")
st.title("Průvodce návrhem energetického systému")
st.caption(
    "Jeden srozumitelný dotazník pro všechny technologie. "
    "Program dopočítá technické parametry pouze tam, kde to podporují dostupná data a modely."
)

if "eso_questionnaire_values" not in st.session_state:
    st.session_state.eso_questionnaire_values = default_questionnaire_values()

st.subheader("Načtení dříve uloženého projektu")
uploaded_project = st.file_uploader("Vyberte exportovaný projektový JSON", type=["json"])
if uploaded_project is not None and st.button("Načíst zadání z JSON"):
    try:
        imported = json.loads(uploaded_project.getvalue().decode("utf-8"))
        if not isinstance(imported, dict):
            raise TypeError("Kořen JSON souboru musí být objekt.")
        if imported.get("schema_version") != "1.0.0":
            raise ValueError("Nepodporovaná verze projektového schématu.")
        imported_values = imported.get("questionnaire_answers")
        if not isinstance(imported_values, dict):
            raise TypeError("Soubor neobsahuje questionnaire_answers ve formě objektu.")
        validate_questionnaire_values(imported_values)
        st.session_state.eso_questionnaire_values = imported_values
        for state_key in list(st.session_state.keys()):
            if state_key.startswith("wizard_"):
                del st.session_state[state_key]
        st.session_state["project_values_confirmed"] = False
        st.success("Zadání bylo načteno. Potvrďte znovu správnost hodnot pro aktuální objekt.")
        st.rerun()
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        st.error(f"Projektový soubor nelze načíst: {exc}")

values = st.session_state.eso_questionnaire_values

st.warning(
    "Předvyplněná čísla jsou pouze ukázkové hodnoty, nikoli údaje o vaší nemovitosti. "
    "Před vyhodnocením je potvrďte nebo nahraďte. Pokud údaj neznáte, ponechte jej jako "
    "neznámý pouze tam, kde to popisek výslovně umožňuje."
)

tabs = st.tabs([section.title_cs for section in QUESTIONNAIRE_SECTIONS])
for tab, section in zip(tabs, QUESTIONNAIRE_SECTIONS):
    with tab:
        st.subheader(section.title_cs)
        st.write(section.description_cs)
        for field in (item for item in section.fields if not item.advanced):
            key = f"wizard_{field.key}"
            label = field.label_cs + (f" ({field.unit})" if field.unit else "")
            if field.kind == "number":
                value = st.number_input(
                    label, min_value=0.0, value=float(values[field.key]),
                    help=field.help_cs or None, key=key,
                )
            elif field.kind == "select":
                value = st.selectbox(
                    label, field.options, index=field.options.index(values[field.key]),
                    help=field.help_cs or None, key=key,
                )
            elif field.kind == "text":
                value = st.text_input(
                    label, value=str(values[field.key]), help=field.help_cs or None, key=key,
                )
            else:
                value = st.checkbox(
                    label, value=bool(values[field.key]), help=field.help_cs or None, key=key,
                )
            values[field.key] = value

        advanced = [item for item in section.fields if item.advanced]
        if advanced:
            with st.expander("Pokročilé nastavení (nepovinné)"):
                for field in advanced:
                    key = f"wizard_{field.key}"
                    label = field.label_cs + (f" ({field.unit})" if field.unit else "")
                    values[field.key] = st.number_input(
                        label, min_value=0.0, value=float(values[field.key]),
                        help=field.help_cs or None, key=key,
                    )

st.divider()
confirmed = st.checkbox(
    "Potvrzuji, že zadané hodnoty (včetně případných předvyplněných) odpovídají řešené nemovitosti.",
    value=False,
    help="Bez potvrzení budou výchozí hodnoty označeny jako ilustrativní a ostatní jako neověřené.",
    key="project_values_confirmed",
)

try:
    envelope = build_project_envelope(values, confirmed=confirmed)
    payload = envelope.to_dict()
    st.subheader("Datový model projektu")
    st.write("Dotazník je převeden do společného projektového modelu. Neznámé nebo zatím nepodporované položky zůstávají zachované.")
    provenance_counts = {}
    for item in envelope.input_provenance.values():
        provenance_counts[item.source] = provenance_counts.get(item.source, 0) + 1
    st.json({
        "verze_schematu": envelope.schema_version,
        "pocet_vstupu": len(envelope.questionnaire_answers),
        "puvod_vstupu": provenance_counts,
        "uprednostnene_technologie": list(envelope.technology_priorities),
        "jiz_instalovane_technologie": list(envelope.installed_technologies),
    })

    with st.expander("Původ a jistota každého vstupu"):
        st.dataframe([{
            "Vstup": key,
            "Původ": item.source,
            "Jistota": item.confidence,
            "Potvrzeno": item.confirmed,
            "Poznámka": item.note_cs,
        } for key, item in envelope.input_provenance.items()], use_container_width=True, hide_index=True)

    left, right = st.columns(2)
    with left:
        if st.button("Uložit projekt do aktuální relace", type="primary", use_container_width=True):
            st.session_state.eso_project_envelope = payload
            st.success("Projektový model je uložen v aktuální relaci aplikace.")
    with right:
        st.download_button(
            "Exportovat kompletní projekt (JSON)",
            data=json.dumps(payload, ensure_ascii=False, indent=2),
            file_name="energeticky_projekt.json",
            mime="application/json",
            use_container_width=True,
        )


    if st.button("Automaticky navrhnout pískovou baterii z tohoto zadání", use_container_width=True):
        sand_inputs = build_sand_battery_design_input(values)
        sand_result = design_sand_battery(sand_inputs)
        chosen = sand_result.selected_variant
        st.subheader("Předběžný návrh pískové baterie")
        st.caption(
            "Stav dat: ASSUMED_SCREENING. Výpočet používá předpokládané cp, sypnou hustotu, "
            "využitelný podíl a U izolace; nejde o laboratorní charakterizaci konkrétního písku."
        )
        a, b, c = st.columns(3)
        a.metric("Kapacita", f"{chosen.nominal_capacity_kwh_th:,.1f} kWhₜₕ")
        b.metric("Hmotnost písku", f"{chosen.sand_mass_kg:,.0f} kg")
        c.metric("Objem lože", f"{chosen.sand_volume_m3:,.1f} m³")
        st.write("**Tři návrhové varianty**")
        st.dataframe([{
            "Varianta": item.name,
            "Autonomie (dny)": round(item.autonomy_days, 2),
            "Kapacita (kWhₜₕ)": round(item.nominal_capacity_kwh_th, 1),
            "Písek (t)": round(item.sand_mass_kg / 1000, 2),
            "Objem (m³)": round(item.sand_volume_m3, 2),
            "Nabíjení (h)": round(item.estimated_charge_time_hours, 1)
            if item.estimated_charge_time_hours != float("inf") else None,
        } for item in sand_result.variants], use_container_width=True)
        for assumption in sand_result.assumptions:
            st.write(f"- {assumption}")
        for warning in chosen.warnings:
            st.warning(warning)

    if st.button("Spustit orientační vyhodnocení podporovaných částí", use_container_width=True):
        if not confirmed:
            st.error("Nejdříve potvrďte, že zadané hodnoty odpovídají řešenému objektu.")
        else:
            result = analyze_project(envelope.config)
            st.subheader("Orientační roční screening")
            st.caption(
                "Tento výsledek používá současný zjednodušený roční model. "
                "Nejde o hodinovou simulaci ani o optimalizovaný návrh zařízení."
            )
            a, b, c = st.columns(3)
            a.metric("Odhadovaný výkon FVE", f"{result['pv_capacity_kwp']} kWp")
            b.metric("Roční výroba FVE", f"{result['pv_generation_kwh']:,.0f} kWh")
            c.metric("Orientační soběstačnost", f"{result['screening_self_sufficiency_pct']} %")
            st.write("**Roční bilance (screening)**")
            st.json({
                key: result[key]
                for key in (
                    "annual_electricity_demand_kwh",
                    "ev_demand_kwh",
                    "heat_pump_electricity_kwh",
                    "annual_grid_import_screening_kwh",
                    "annual_surplus_screening_kwh",
                )
            })
            st.write("**Modelované položky**")
            st.dataframe(result["technology_estimates"], use_container_width=True)
            st.warning("Omezení a chybějící modely")
            for warning in result["warnings"]:
                st.write(f"- {warning}")
except (ValueError, KeyError) as exc:
    st.error(f"Projekt nelze převést do výpočetního modelu: {exc}")

st.subheader("Stav připravenosti technologií")
st.caption("Přehled rozlišuje existující samostatný model od skutečného napojení do projektového výpočtu.")
st.dataframe(technology_readiness_records(), use_container_width=True, hide_index=True)

st.subheader("Přehled zadaných hodnot")
st.json(values)
st.info(
    "Samotné sjednocení vstupů neznamená, že jsou všechny technologie fyzikálně namodelované. "
    "Kde chybí ověřený model nebo data, program musí zobrazit stav „chybí model/data“ "
    "a nesmí dopočítat smyšlený výsledek."
)
