import pytest

from eso.sand_properties import SandThermalConductivityCurve
from eso.sand_thermal_conductivity import (
    packed_bed_effective_conductivity_at_temperature,
    packed_bed_effective_conductivity_with_radiation_at_temperature,
)


def screening_quartz_curve():
    return SandThermalConductivityCurve(
        material_name="Synthetic quartz screening sample",
        material_grade="Synthetic test only",
        points_c_w_m_k=((300.0, 4.0), (800.0, 2.5)),
        source_title="Synthetic test fixture",
        source_reference="No external material measurement",
        measurement_method="Assumed linear test curve",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note="Only for numerical unit tests; not a quartz property dataset.",
    )


def test_particle_conductivity_curve_interpolates_and_refuses_extrapolation():
    curve = screening_quartz_curve()
    assert curve.thermal_conductivity_w_m_k(550.0) == pytest.approx(3.25)
    with pytest.raises(ValueError, match="outside"):
        curve.thermal_conductivity_w_m_k(250.0)


def test_packed_bed_effective_conductivity_is_temperature_dependent_and_traceable():
    curve = screening_quartz_curve()
    at_300_c = packed_bed_effective_conductivity_at_temperature(
        curve, 300.0, 0.4
    )
    at_700_c = packed_bed_effective_conductivity_at_temperature(
        curve, 700.0, 0.4
    )
    assert at_300_c.effective_conductivity_w_m_k > 0
    assert at_700_c.effective_conductivity_w_m_k > 0
    assert at_300_c.effective_conductivity_w_m_k != pytest.approx(
        at_700_c.effective_conductivity_w_m_k
    )
    assert at_300_c.material_data_quality == "ASSUMED_SCREENING"
    assert at_300_c.air_property_temperature_clamped is False


def test_packed_bed_conductivity_rejects_uncovered_air_temperature():
    curve = screening_quartz_curve()
    with pytest.raises(ValueError, match="outside"):
        packed_bed_effective_conductivity_at_temperature(
            curve, 20.0, 0.4
        )



def test_gray_gap_radiation_is_separate_and_adds_to_stagnant_zbs_conductivity():
    curve = screening_quartz_curve()
    base = packed_bed_effective_conductivity_at_temperature(
        curve, 600.0, 0.4
    )
    combined = packed_bed_effective_conductivity_with_radiation_at_temperature(
        curve,
        600.0,
        0.4,
        radiation_gap_length_m=0.001,
        grain_emissivity=0.8,
        radiation_view_factor=0.8,
    )
    assert combined.radiative_conductivity_w_m_k > 0
    assert combined.effective_conductivity_w_m_k > base.effective_conductivity_w_m_k
    assert combined.radiation_model is not None
