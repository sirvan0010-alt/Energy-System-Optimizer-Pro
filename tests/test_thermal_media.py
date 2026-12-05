import pytest

from eso.thermal_media import (
    THERMAL_MEDIA,
    estimate_idle_loss,
    evaluate_storage_economics,
    get_thermal_medium,
    make_sand_bed_spec,
    sensible_capacity_kwh_th,
    size_packed_bed,
)


def test_catalog_covers_sand_rocks_and_ceramics():
    assert get_thermal_medium("quartz_silica").category == "sand"
    assert {"basalt", "granite", "alumina", "castable_ceramic"} <= set(THERMAL_MEDIA)


def test_packed_bed_geometry():
    result = size_packed_bed(1000, 2650, 2, 0.4)
    assert result.particle_volume_m3 == pytest.approx(1000 / 2650)
    assert result.packed_volume_m3 == pytest.approx(1000 / (2650 * 0.6))
    assert result.vessel_inner_diameter_m > 0


def test_capacity():
    assert sensible_capacity_kwh_th(1000, 0.84, 20, 300) == pytest.approx(65.3333333)


def test_material_and_particle_size_are_independent():
    spec = make_sand_bed_spec("basalt", mass_kg=500, bed_height_m=2,
        particle_diameter_m=0.012, maximum_solid_temperature_c=400)
    assert spec.particle_density_kg_m3 == 2768
    assert spec.particle_diameter_m == 0.012


def test_idle_loss_and_perfect_insulation():
    assert estimate_idle_loss(500, .84, 300, 20, 168, 0, 10).heat_lost_kwh_th == pytest.approx(0)
    assert estimate_idle_loss(500, .84, 300, 20, 168, .2, 10).heat_lost_kwh_th > 0


def test_economics_includes_fan_cost():
    result = evaluate_storage_economics(mass_kg=1000, material_price_per_kg=.05,
        vessel_insulation_capex=5000, heater_exchanger_capex=3000,
        lifetime_years=20, discount_rate=.05, annual_maintenance_cost=100,
        annual_fan_electricity_kwh=500, electricity_price_per_kwh=6,
        annual_useful_heat_kwh_th=10000)
    assert result.material_capex == pytest.approx(50)
    assert result.annual_opex == pytest.approx(3100)
    assert result.levelized_heat_cost_per_kwh > 0


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError):
        sensible_capacity_kwh_th(10, .8, 300, 20)
    with pytest.raises(ValueError):
        size_packed_bed(100, 2500, 1, 1)
