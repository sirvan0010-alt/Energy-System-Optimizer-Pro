import math

import pytest

from eso.sand_thermal_conductivity import (
    STEFAN_BOLTZMANN_W_M2_K4,
    effective_thermal_conductivity_zbs_w_m_k,
    radiative_gap_conductivity_w_m_k,
)


def test_zbs_quartz_sand_screening_reference_case():
    # Independently evaluated from the published ZBS cell-model equation.
    result = effective_thermal_conductivity_zbs_w_m_k(
        particle_conductivity_w_m_k=3.771,
        gas_conductivity_w_m_k=0.07477,
        void_fraction=0.40,
    )
    assert result == pytest.approx(0.5322983391, rel=1e-8)


def test_zbs_conductivity_increases_with_particle_conductivity():
    low = effective_thermal_conductivity_zbs_w_m_k(1.0, 0.03, 0.4)
    high = effective_thermal_conductivity_zbs_w_m_k(4.0, 0.03, 0.4)
    assert high > low


def test_zbs_rejects_singular_parameter_regime_and_invalid_inputs():
    with pytest.raises(ValueError, match="singular"):
        effective_thermal_conductivity_zbs_w_m_k(0.1, 0.1, 0.4)
    with pytest.raises(ValueError):
        effective_thermal_conductivity_zbs_w_m_k(3.0, 0.03, 1.0)


def test_radiative_gap_conductivity_matches_linearized_gray_surface_limit():
    temperature_c = 500.0
    emissivity = 0.8
    gap = 0.01
    result = radiative_gap_conductivity_w_m_k(
        temperature_c, temperature_c, emissivity, emissivity, gap
    )
    temperature_k = temperature_c + 273.15
    effective_emissivity = emissivity / (2.0 - emissivity)
    expected_h = (
        4.0 * effective_emissivity * STEFAN_BOLTZMANN_W_M2_K4
        * temperature_k**3
    )
    assert result == pytest.approx(expected_h * gap)


def test_radiation_decreases_when_view_factor_decreases():
    full_view = radiative_gap_conductivity_w_m_k(500, 300, 0.8, 0.8, 0.01)
    partial_view = radiative_gap_conductivity_w_m_k(
        500, 300, 0.8, 0.8, 0.01, view_factor=0.5
    )
    assert 0 < partial_view < full_view


def test_radiation_rejects_invalid_surface_parameters():
    with pytest.raises(ValueError):
        radiative_gap_conductivity_w_m_k(500, 300, 0.0, 0.8, 0.01)
    with pytest.raises(ValueError):
        radiative_gap_conductivity_w_m_k(500, 300, 0.8, 0.8, 0.0)
