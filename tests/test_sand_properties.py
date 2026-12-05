import pytest

from eso.sand_properties import (
    SandHeatCapacityCurve,
    constant_cp_screening_curve,
)


def make_curve() -> SandHeatCapacityCurve:
    return SandHeatCapacityCurve(
        material_name="Test silica",
        material_grade="Synthetic test dataset",
        points_c_kj_kg_k=((0.0, 1.0), (100.0, 3.0)),
        source_title="Unit-test fixture",
        source_reference="Test-only data; not a material recommendation",
        measurement_method="Synthetic linear function",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="No physical material claim",
    )


def test_cp_interpolation_is_linear_and_bounded():
    curve = make_curve()
    assert curve.specific_heat_kj_kg_k(50.0) == pytest.approx(2.0)
    assert curve.specific_heat_kj_kg_k(100.0) == pytest.approx(3.0)
    with pytest.raises(ValueError, match="outside"):
        curve.specific_heat_kj_kg_k(101.0)


def test_enthalpy_integrates_linear_cp_exactly():
    curve = make_curve()
    # Integral from 0 to 50 of cp(T) = 1 + 0.02*T is 75 kJ/kg.
    assert curve.specific_enthalpy_kj_kg(50.0) == pytest.approx(75.0)
    assert curve.specific_enthalpy_kj_kg(100.0) == pytest.approx(200.0)


def test_enthalpy_temperature_round_trip():
    curve = make_curve()
    for temperature in (0.0, 1.0, 25.0, 50.0, 99.0, 100.0):
        enthalpy = curve.specific_enthalpy_kj_kg(temperature)
        recovered = curve.temperature_from_specific_enthalpy_kj_kg(enthalpy)
        assert recovered == pytest.approx(temperature, abs=1e-10)


def test_enthalpy_inversion_rejects_extrapolation():
    curve = make_curve()
    with pytest.raises(ValueError, match="outside"):
        curve.temperature_from_specific_enthalpy_kj_kg(200.1)
    with pytest.raises(ValueError):
        curve.temperature_from_specific_enthalpy_kj_kg(-0.1)


def test_curve_rejects_duplicate_or_non_monotonic_temperatures():
    with pytest.raises(ValueError, match="strictly increasing"):
        SandHeatCapacityCurve(
            material_name="Invalid",
            material_grade="Invalid",
            points_c_kj_kg_k=((0.0, 1.0), (0.0, 2.0)),
            source_title="Test",
            source_reference="Test",
            measurement_method="Test",
            data_quality="ASSUMED_SCREENING",
            uncertainty_note="Test",
        )


def test_constant_cp_screening_curve_preserves_legacy_energy_calculation():
    curve = constant_cp_screening_curve(0.84, 20.0, 500.0)
    enthalpy = curve.specific_enthalpy_kj_kg(500.0)
    assert enthalpy == pytest.approx(0.84 * (500.0 - 20.0))
    assert curve.data_quality == "ASSUMED_SCREENING"
