from eso.questionnaire import (
    QUESTIONNAIRE_SECTIONS,
    default_questionnaire_values,
    validate_questionnaire_schema,
)


def test_questionnaire_schema_is_valid_and_has_unique_keys():
    validate_questionnaire_schema()
    keys = [field.key for section in QUESTIONNAIRE_SECTIONS for field in section.fields]
    assert len(keys) == len(set(keys))


def test_defaults_cover_every_questionnaire_field():
    defaults = default_questionnaire_values()
    fields = [field for section in QUESTIONNAIRE_SECTIONS for field in section.fields]
    assert len(defaults) == len(fields)
    for field in fields:
        assert defaults[field.key] == field.default


def test_all_major_energy_families_are_present():
    families = {section.technology_family for section in QUESTIONNAIRE_SECTIONS}
    assert {"cross_cutting", "grid", "pv", "wind", "heat_pump", "thermal_generation", "storage", "mobility", "automation"} <= families


def test_every_section_has_user_facing_content():
    for section in QUESTIONNAIRE_SECTIONS:
        assert section.title_cs and section.description_cs and section.fields
