import pytest

from eso.air_properties import (
    REFERENCE_PRESSURE_PA,
    air_properties_at_temperature,
    air_specific_enthalpy_j_kg,
    air_temperature_from_specific_enthalpy_k,
)


def test_air_properties_return_source_values_at_300_kelvin():
    result = air_properties_at_temperature(300.0)
    assert result.density_kg_m3 == pytest.approx(1.1774)
    assert result.specific_heat_j_kg_k == pytest.approx(1005.7)
    assert result.dynamic_viscosity_pa_s == pytest.approx(1.85e-5)
    assert result.thermal_conductivity_w_m_k == pytest.approx(0.02624)
    assert result.source_temperature_clamped is False


def test_air_properties_interpolate_linearly_between_source_rows():
    result = air_properties_at_temperature(325.0)
    assert result.density_kg_m3 == pytest.approx((1.1774 + 0.9980) / 2)
    assert result.specific_heat_j_kg_k == pytest.approx((1005.7 + 1009.0) / 2)
    assert result.dynamic_viscosity_pa_s == pytest.approx((1.85e-5 + 2.08e-5) / 2)
    assert result.thermal_conductivity_w_m_k == pytest.approx((0.02624 + 0.03003) / 2)


def test_air_density_scales_with_pressure_under_ideal_gas_assumption():
    atmospheric = air_properties_at_temperature(500.0)
    doubled = air_properties_at_temperature(500.0, 2 * REFERENCE_PRESSURE_PA)
    assert doubled.density_kg_m3 == pytest.approx(2 * atmospheric.density_kg_m3)
    assert doubled.specific_heat_j_kg_k == pytest.approx(atmospheric.specific_heat_j_kg_k)
    assert doubled.dynamic_viscosity_pa_s == pytest.approx(atmospheric.dynamic_viscosity_pa_s)


def test_air_property_table_rejects_silent_extrapolation():
    with pytest.raises(ValueError, match="covers"):
        air_properties_at_temperature(293.15)


def test_air_property_table_requires_explicit_clamp_outside_range():
    result = air_properties_at_temperature(293.15, allow_temperature_clamp=True)
    assert result.temperature_k == pytest.approx(300.0)
    assert result.source_temperature_clamped is True


def test_air_property_inputs_must_be_positive_and_finite():
    with pytest.raises(ValueError):
        air_properties_at_temperature(float("nan"))
    with pytest.raises(ValueError):
        air_properties_at_temperature(500.0, pressure_pa=0.0)



def test_air_enthalpy_integrates_cp_curve_and_inverts_temperature():
    enthalpy = air_specific_enthalpy_j_kg(350.0)
    expected = 0.5 * (1005.7 + 1009.0) * 50.0
    assert enthalpy == pytest.approx(expected)
    recovered = air_temperature_from_specific_enthalpy_k(enthalpy)
    assert recovered == pytest.approx(350.0, abs=1e-8)


def test_air_enthalpy_low_temperature_extension_is_explicit():
    with pytest.raises(ValueError, match="starts at 300 K"):
        air_specific_enthalpy_j_kg(293.15)
    enthalpy = air_specific_enthalpy_j_kg(
        293.15, allow_low_temperature_extension=True
    )
    recovered = air_temperature_from_specific_enthalpy_k(
        enthalpy, allow_low_temperature_extension=True
    )
    assert recovered == pytest.approx(293.15)


def test_air_enthalpy_rejects_high_temperature_extrapolation():
    with pytest.raises(ValueError, match="ends at 1200 K"):
        air_specific_enthalpy_j_kg(1201.0)
