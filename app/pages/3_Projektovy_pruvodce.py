"""Unified Czech project wizard for every ESO technology family."""
import json
import streamlit as st
from eso.questionnaire import QUESTIONNAIRE_SECTIONS, default_questionnaire_values

st.set_page_config(page_title="Průvodce návrhem energetického systému", page_icon="⚡", layout="wide")
st.title("Průvodce návrhem energetického systému")
st.caption("Jeden srozumitelný dotazník pro všechny technologie. Program dopočítá technické parametry, které lze spolehlivě odvodit.")

if "eso_questionnaire_values" not in st.session_state:
    st.session_state.eso_questionnaire_values = default_questionnaire_values()
values = st.session_state.eso_questionnaire_values
st.warning("Předvyplněná čísla jsou pouze ukázkové hodnoty, nikoli údaje o vaší nemovitosti. Před skutečným výpočtem je potvrďte nebo nahraďte. Pokud údaj neznáte, ponechte jej jako neznámý pouze tam, kde to popisek výslovně umožňuje.")

tabs = st.tabs([section.title_cs for section in QUESTIONNAIRE_SECTIONS])
for tab, section in zip(tabs, QUESTIONNAIRE_SECTIONS):
    with tab:
        st.subheader(section.title_cs)
        st.write(section.description_cs)
        for field in (f for f in section.fields if not f.advanced):
            key = f"wizard_{field.key}"
            label = field.label_cs + (f" ({field.unit})" if field.unit else "")
            if field.kind == "number":
                value = st.number_input(label, min_value=0.0, value=float(values[field.key]), help=field.help_cs or None, key=key)
            elif field.kind == "select":
                value = st.selectbox(label, field.options, index=field.options.index(values[field.key]), help=field.help_cs or None, key=key)
            elif field.kind == "text":
                value = st.text_input(label, value=str(values[field.key]), help=field.help_cs or None, key=key)
            else:
                value = st.checkbox(label, value=bool(values[field.key]), help=field.help_cs or None, key=key)
            values[field.key] = value
        advanced = [f for f in section.fields if f.advanced]
        if advanced:
            with st.expander("Pokročilé nastavení (nepovinné)"):
                for field in advanced:
                    key = f"wizard_{field.key}"
                    label = field.label_cs + (f" ({field.unit})" if field.unit else "")
                    values[field.key] = st.number_input(label, min_value=0.0, value=float(values[field.key]), help=field.help_cs or None, key=key)

st.divider()
left, right = st.columns(2)
with left:
    if st.button("Uložit vstupy do přehledu projektu", type="primary", use_container_width=True):
        st.session_state.eso_questionnaire_values = values
        st.success("Vstupy jsou uloženy v aktuální relaci aplikace.")
with right:
    st.download_button("Exportovat zadání projektu (JSON)", data=json.dumps(values, ensure_ascii=False, indent=2), file_name="energeticky_projekt_zadani.json", mime="application/json", use_container_width=True)

st.subheader("Přehled zadání")
st.json(values)
st.warning("Tento průvodce sjednocuje vstupy pro celý program. Fyzikální modely se připojují postupně; kde chybí ověřený model nebo data, program nesmí předstírat hotový návrh.")
