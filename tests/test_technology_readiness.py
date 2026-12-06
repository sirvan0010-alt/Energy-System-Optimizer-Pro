from eso.technology_readiness import technology_readiness


def test_readiness_register_covers_all_major_questionnaire_families():
    keys = {item.key for item in technology_readiness()}
    assert {
        "pv", "wind", "heat_pump", "electric_battery", "hot_water_storage",
        "sand_storage", "pcm_storage", "ev_smart_charging", "micro_hydro",
        "thermal_generation", "automation",
    } <= keys


def test_missing_models_are_not_marked_as_available_or_connected():
    for item in technology_readiness():
        if item.status == "missing_model":
            assert item.model_available is False
            assert item.connected_to_project_screening is False


def test_screening_connection_is_explicit_and_scope_is_documented():
    for item in technology_readiness():
        assert item.name_cs
        assert item.scope_cs
        assert item.missing_data_or_work_cs
        if item.connected_to_project_screening:
            assert item.model_available
