import pytest

from eso.sand_thermal_conductivity import (
    effective_thermal_conductivity_zbs_w_m_k,
    literature_silica_sand_bed_effective_conductivity_w_m_k,
)


def test_literature_silica_bed_reference_curve_matches_published_fit():
    assert literature_silica_sand_bed_effective_conductivity_w_m_k(
        273.0
    ) == pytest.approx(0.318811)
    assert literature_silica_sand_bed_effective_conductivity_w_m_k(
        1273.0
    ) == pytest.approx(0.625811)


def test_literature_silica_bed_reference_curve_refuses_extrapolation():
    with pytest.raises(ValueError, match="outside"):
        literature_silica_sand_bed_effective_conductivity_w_m_k(1273.1)



def test_zbs_screening_matches_independent_high_temperature_silica_bed_reference():
    # Verheijen (2003), Eqs. 4.37–4.41. The reference is another silica-sand
    # batch at bulk density 1605 kg/m3, not pool-filter sand.
    void_fraction = 1.0 - 1605.0 / 2650.0
    relative_errors = []
    for temperature_k in (273.0, 500.0, 800.0, 1000.0, 1273.0):
        particle_k = (
            2.81 + 8.60e2 / temperature_k + 2.11e5 / temperature_k**2
        )
        gas_k = 1.20e-2 + 5.50e-5 * temperature_k
        predicted = effective_thermal_conductivity_zbs_w_m_k(
            particle_k, gas_k, void_fraction
        )
        measured = literature_silica_sand_bed_effective_conductivity_w_m_k(
            temperature_k
        )
        relative_errors.append(abs(predicted - measured) / measured)
    assert max(relative_errors) < 0.15
