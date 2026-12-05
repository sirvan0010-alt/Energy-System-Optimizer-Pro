import pytest

from eso.enthalpy import (
    NIST_SOURCE,
    nist_quartz_data,
    quartz_enthalpy_j_kg,
    quartz_specific_heat_j_kg_k,
    quartz_temperature_from_enthalpy_c,
)


def test_nist_reference_dataset_has_traceable_measured_points():
    data = nist_quartz_data()
    assert len(data) > 80
    assert data[0].temperature_k == pytest.approx(340.3)
    assert data[0].specific_heat_j_kg_k == pytest.approx(811.9)
    assert data[0].status == "measured_reference_quartz"
    assert 11 in data[-20].source_series or any(11 in row.source_series for row in data)
    assert "Hemingway" in NIST_SOURCE


def test_quartz_cp_rises_with_temperature_outside_transition_peak():
    assert quartz_specific_heat_j_kg_k(20) > 700
    assert quartz_specific_heat_j_kg_k(300) > quartz_specific_heat_j_kg_k(20)
    assert quartz_specific_heat_j_kg_k(400) > quartz_specific_heat_j_kg_k(300)


def test_nist_measured_alpha_beta_transition_peak_is_preserved():
    cp_peak = quartz_specific_heat_j_kg_k(845.9 - 273.15)
    cp_before = quartz_specific_heat_j_kg_k(843.9 - 273.15)
    cp_after = quartz_specific_heat_j_kg_k(848.9 - 273.15)
    assert cp_peak > 4000
    assert cp_peak > cp_before * 2
    assert cp_peak > cp_after * 2


def test_enthalpy_integral_is_monotonic_and_zero_at_reference():
    assert quartz_enthalpy_j_kg(20, 20) == pytest.approx(0)
    h_100 = quartz_enthalpy_j_kg(100, 20)
    h_500 = quartz_enthalpy_j_kg(500, 20)
    assert h_100 > 0
    assert h_500 > h_100


@pytest.mark.parametrize("temperature_c", [20, 100, 300, 500, 570, 580, 650])
def test_enthalpy_temperature_inverse(temperature_c):
    enthalpy = quartz_enthalpy_j_kg(temperature_c, 20)
    recovered = quartz_temperature_from_enthalpy_c(enthalpy, 20)
    assert recovered == pytest.approx(temperature_c, abs=1e-7)


def test_reverse_enthalpy_integral_is_antisymmetric():
    forward = quartz_enthalpy_j_kg(500, 20)
    reverse = quartz_enthalpy_j_kg(20, 500)
    assert reverse == pytest.approx(-forward)
