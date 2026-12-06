from eso.sand_material_catalog import (
    SAND_MATERIAL_CATALOG,
    get_sand_material_catalog_entry,
    list_sand_material_catalog,
)


def test_supplier_quartz_grades_are_distinct_and_source_traceable():
    entries = [
        entry for entry in list_sand_material_catalog()
        if entry.data_quality == "SUPPLIER_TYPICAL"
    ]
    assert len(entries) == 3
    assert len({entry.key for entry in entries}) == 3
    assert {entry.grade for entry in entries} == {
        "0,4–0,8 mm", "1,0–1,6 mm", "2,0–3,15 mm"
    }
    assert all("evers.de" in entry.source_reference for entry in entries)


def test_supplier_typical_values_are_not_misrepresented_as_batch_measurements():
    entry = get_sand_material_catalog_entry("evers_quartz_0_4_0_8")
    assert entry.particle_density_kg_m3 == 2650.0
    assert entry.bulk_density_min_kg_m3 == 1400.0
    assert entry.bulk_density_max_kg_m3 == 1600.0
    assert entry.sio2_mass_fraction == 0.970
    assert "not a batch certificate" in entry.source_data_scope.lower()


def test_missing_thermal_curves_block_material_thermal_design_readiness():
    for entry in SAND_MATERIAL_CATALOG.values():
        assert not entry.thermal_design_ready
        assert entry.missing_thermal_properties == (
            "cp(T)", "lambda_particle(T)", "lambda_effective_bed(T)"
        )
        assert entry.specific_heat_curve_id is None
        assert entry.particle_conductivity_curve_id is None
        assert entry.packed_bed_conductivity_curve_id is None


def test_legacy_materials_are_explicit_assumptions_not_supplier_data():
    coarse = get_sand_material_catalog_entry("legacy_coarse_silica_0_8_2")
    grit = get_sand_material_catalog_entry("legacy_silica_grit_2_5")
    assert coarse.data_quality == "ASSUMED_SCREENING"
    assert grit.data_quality == "ASSUMED_SCREENING"
    assert coarse.grain_size_min_mm == 0.8
    assert coarse.grain_size_max_mm == 2.0
    assert grit.grain_size_min_mm == 2.0
    assert grit.grain_size_max_mm == 5.0


def test_unknown_material_key_has_domain_error():
    try:
        get_sand_material_catalog_entry("not-a-real-material")
    except ValueError as exc:
        assert "Unknown sand material" in str(exc)
    else:
        raise AssertionError("Unknown material key must be rejected")
