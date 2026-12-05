import pytest

from eso.packed_bed_transport import (
    calculate_axial_transport_conductivity,
    calculate_wakao_kagei_axial_transport,
    rosseland_radiative_conductivity_w_m_k,
    wakao_kagei_axial_gas_conductivity_w_m_k,
)


def test_axial_transport_keeps_radial_solid_input_separate_and_adds_gas_term():
    result = calculate_axial_transport_conductivity(
        mean_temperature_k=500.0,
        particle_reynolds_number=0.5,
        prandtl_number=0.7,
        gas_thermal_conductivity_w_m_k=0.04,
        void_fraction=0.4,
        solid_axial_conductivity_w_m_k=0.2,
    )
    assert result.gas_axial_w_m_k == pytest.approx(0.0112)
    assert result.total_axial_w_m_k == pytest.approx(0.2112)
    assert result.radiative_w_m_k == 0.0


def test_rosseland_radiation_requires_optically_thick_confirmation():
    with pytest.raises(ValueError, match="optically thick"):
        calculate_axial_transport_conductivity(
            mean_temperature_k=800.0,
            particle_reynolds_number=2.0,
            prandtl_number=0.7,
            gas_thermal_conductivity_w_m_k=0.05,
            void_fraction=0.4,
            solid_axial_conductivity_w_m_k=0.2,
            rosseland_extinction_coefficient_m_inv=100.0,
        )
    result = calculate_axial_transport_conductivity(
        mean_temperature_k=800.0,
        particle_reynolds_number=2.0,
        prandtl_number=0.7,
        gas_thermal_conductivity_w_m_k=0.05,
        void_fraction=0.4,
        solid_axial_conductivity_w_m_k=0.2,
        rosseland_extinction_coefficient_m_inv=100.0,
        optically_thick_assumption_confirmed=True,
    )
    assert result.radiative_w_m_k == pytest.approx(
        rosseland_radiative_conductivity_w_m_k(800.0, 100.0)
    )
    assert result.total_axial_w_m_k > 0.2



def test_wakao_kagei_axial_dispersion_correlation():
    gas_axial = wakao_kagei_axial_gas_conductivity_w_m_k(0.04, 0.5, 0.7)
    assert gas_axial == pytest.approx(0.287)
    result = calculate_wakao_kagei_axial_transport(
        gas_thermal_conductivity_w_m_k=0.04,
        particle_reynolds_number=0.5,
        prandtl_number=0.7,
        solid_axial_conductivity_w_m_k=0.2,
        mean_temperature_k=500.0,
    )
    assert result.total_axial_w_m_k == pytest.approx(0.487)
    assert result.gas_axial_model.startswith("Wakao-Kagei-1982")
