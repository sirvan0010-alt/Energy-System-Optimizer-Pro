import pytest

from eso.questionnaire import default_questionnaire_values
from eso.questionnaire_adapter import (
    build_project_envelope,
    validate_questionnaire_values,
)


def test_default_answers_are_preserved_as_illustrative_not_project_data():
    values = default_questionnaire_values()
    envelope = build_project_envelope(values)
    assert envelope.input_provenance["annual_electricity_kwh"].source == "illustrative_default"
    assert envelope.config.annual_electricity_kwh == 5000
    assert envelope.schema_version == "1.0.0"


def test_confirmed_answers_are_marked_as_user_confirmed():
    values = default_questionnaire_values()
    values["annual_electricity_kwh"] = 4200
    envelope = build_project_envelope(values, confirmed=True)
    assert envelope.input_provenance["annual_electricity_kwh"].source == "user_confirmed"
    assert envelope.input_provenance["annual_electricity_kwh"].confirmed is True


def test_unconfirmed_changed_value_is_not_mislabeled_as_measured():
    values = default_questionnaire_values()
    values["annual_electricity_kwh"] = 4200
    envelope = build_project_envelope(values)
    assert envelope.input_provenance["annual_electricity_kwh"].source == "user_input_unconfirmed"
    assert "Odhad uživatele" in envelope.input_provenance["annual_electricity_kwh"].note_cs


def test_technology_preference_and_installed_state_survive_legacy_mapping():
    values = default_questionnaire_values()
    values["pv_mode"] = "Upřednostnit"
    values["sand_storage_mode"] = "Již instalováno"
    envelope = build_project_envelope(values)
    assert envelope.technology_modes["pv"] == "Upřednostnit"
    assert envelope.technology_priorities == ("pv",)
    assert envelope.installed_technologies == ("sand_storage",)
    assert envelope.config.technologies.pv == "auto"
    assert envelope.config.technologies.sand_storage == "enabled"


def test_invalid_missing_unknown_and_nonfinite_values_are_rejected():
    values = default_questionnaire_values()
    broken = dict(values)
    del broken["annual_electricity_kwh"]
    with pytest.raises(ValueError, match="Missing"):
        validate_questionnaire_values(broken)
    broken = dict(values, unexpected=1)
    with pytest.raises(ValueError, match="Unknown"):
        validate_questionnaire_values(broken)
    broken = dict(values, annual_electricity_kwh=float("nan"))
    with pytest.raises(ValueError, match="finite"):
        validate_questionnaire_values(broken)


def test_percentage_bounds_are_validated():
    values = default_questionnaire_values()
    values["target_self_sufficiency_pct"] = 101
    with pytest.raises(ValueError, match="between 0 and 100"):
        build_project_envelope(values)


def test_json_export_contains_config_answers_provenance_and_technology_intent():
    values = default_questionnaire_values()
    payload = build_project_envelope(values).to_dict()
    assert "config" in payload
    assert "questionnaire_answers" in payload
    assert "input_provenance" in payload
    assert "technology_modes" in payload


def test_shared_questionnaire_builds_sand_designer_input():
    from eso.questionnaire_adapter import build_sand_battery_design_input
    from eso.sand_autodesign import design_sand_battery

    values = default_questionnaire_values()
    values["sand_application"] = "Vytápění domu"
    values["sand_charging_source"] = "Fotovoltaika"
    values["sand_sizing_preference"] = "Energeticky výhodná varianta"
    inputs = build_sand_battery_design_input(values)
    result = design_sand_battery(inputs)
    assert inputs.application == "heating"
    assert inputs.charging_source == "pv"
    assert result.selected_variant.name.startswith("Energeticky výhodná")
    assert len(result.variants) == 3
    assert result.selected_variant.material_data_quality == "ASSUMED_SCREENING"


def test_v2x_and_biomass_selections_are_mapped_without_guessing_compatibility():
    values = default_questionnaire_values()
    envelope = build_project_envelope(values)
    assert envelope.config.technologies.v2h == "auto"
    values["ev_v2x_mode"] = "V2H požaduji"
    values["boiler_mode"] = "Pelety"
    envelope = build_project_envelope(values)
    assert envelope.config.technologies.v2h == "enabled"
    assert envelope.config.technologies.biomass_backup == "enabled"
    values["ev_v2x_mode"] = "Nepoužívat"
    envelope = build_project_envelope(values)
    assert envelope.config.technologies.v2h == "disabled"
