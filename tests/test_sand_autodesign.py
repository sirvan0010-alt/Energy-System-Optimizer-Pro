import pytest

from eso.sand_autodesign import SandAutoDesignInput, design_sand_battery


def request(**changes):
    values = {
        "application": "both",
        "annual_heat_demand_kwh": 12000.0,
        "annual_dhw_demand_kwh": 2500.0,
        "charging_source": "pv",
        "available_charge_power_kw": 8.0,
        "autonomy_days": 1.0,
        "material_key": "automatic",
        "sizing_preference": "balanced",
    }
    values.update(changes)
    return SandAutoDesignInput(**values)


def test_questionnaire_returns_three_automatically_sized_variants():
    result = design_sand_battery(request())
    assert len(result.variants) == 3
    assert result.selected_variant.name == "Vyvážená"
    assert result.selected_variant.sand_mass_kg > 0
    assert result.selected_variant.sand_volume_m3 > 0
    assert result.selected_variant.material_data_quality == "ASSUMED_SCREENING"
    assert result.selected_variant.material_catalog_key == "evers_quartz_0_4_0_8"
    assert result.selected_variant.missing_thermal_properties == (
        "cp(T)", "lambda_particle(T)", "lambda_effective_bed(T)"
    )


def test_capacity_scales_with_autonomy():
    result = design_sand_battery(request())
    small, balanced, large = result.variants
    assert small.nominal_capacity_kwh_th < balanced.nominal_capacity_kwh_th
    assert large.nominal_capacity_kwh_th == pytest.approx(2 * balanced.nominal_capacity_kwh_th)


def test_heat_demand_selection():
    assert design_sand_battery(request(application="heating")).daily_heat_demand_kwh_th == pytest.approx(12000 / 365)
    assert design_sand_battery(request(application="dhw")).daily_heat_demand_kwh_th == pytest.approx(2500 / 365)
    assert design_sand_battery(request()).daily_heat_demand_kwh_th == pytest.approx(14500 / 365)


def test_zero_charge_power_has_no_finite_charge_time():
    result = design_sand_battery(request(available_charge_power_kw=0))
    assert result.selected_variant.estimated_charge_time_hours == float("inf")


@pytest.mark.parametrize("changes", [
    {"annual_heat_demand_kwh": -1},
    {"available_charge_power_kw": -2},
    {"autonomy_days": 0},
    {"application": "unknown"},
    {"material_key": "unknown"},
    {"heat_delivery": "unknown"},
])
def test_invalid_inputs_are_rejected(changes):
    with pytest.raises(ValueError):
        design_sand_battery(request(**changes))


def test_energy_favorable_variant_is_explicit_and_has_lower_relative_standing_loss():
    result = design_sand_battery(request(sizing_preference="energy_efficiency"))
    small, _balanced, large = result.variants
    assert result.selected_variant.name.startswith("Energeticky výhodná")
    assert large.estimated_standing_loss_kw / large.nominal_capacity_kwh_th < (
        small.estimated_standing_loss_kw / small.nominal_capacity_kwh_th
    )


@pytest.mark.parametrize(
    ("material_key", "catalog_key", "density_min", "density_max", "source_fragment"),
    [
        ("pool_filter_0_4_0_8", "evers_quartz_0_4_0_8", 1400.0, 1600.0, "evers.de"),
        ("coarse_silica_0_8_2", "legacy_coarse_silica_0_8_2", 1600.0, 1600.0, "internal://"),
        ("silica_grit_2_5", "legacy_silica_grit_2_5", 1600.0, 1600.0, "internal://"),
        ("evers_quartz_1_0_1_6", "evers_quartz_1_0_1_6", 1400.0, 1600.0, "evers.de"),
        ("evers_quartz_2_0_3_15", "evers_quartz_2_0_3_15", 1400.0, 1600.0, "evers.de"),
    ],
)
def test_autodesigner_uses_catalog_material_and_exposes_density_provenance(
    material_key, catalog_key, density_min, density_max, source_fragment
):
    variant = design_sand_battery(request(material_key=material_key)).selected_variant
    assert variant.material_catalog_key == catalog_key
    assert variant.bulk_density_min_kg_m3 == density_min
    assert variant.bulk_density_max_kg_m3 == density_max
    assert variant.bulk_density_used_kg_m3 == (density_min + density_max) / 2
    assert source_fragment in variant.material_source_reference
