import pytest

from eso.sand_thermal_conductivity import (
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
