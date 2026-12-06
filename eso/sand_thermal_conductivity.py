"""Screening correlations for heat conduction and radiation in packed sand beds.

The stagnant ZBS implementation follows the cell-model expression reproduced
in the cited packed-bed transport reference. Radiation is deliberately exposed
as a separate gray-surface gap estimate; it is not silently folded into ZBS.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite, log, sqrt

from .air_properties import REFERENCE_PRESSURE_PA, air_properties_at_temperature
from .sand_properties import SandThermalConductivityCurve

STEFAN_BOLTZMANN_W_M2_K4 = 5.670374419e-8
ZBS_REFERENCE_EXPONENT = 10.0 / 9.0
ZBS_SPHERE_SHAPE_FACTOR = 1.25

LITERATURE_SILICA_BED_REFERENCE_MIN_K = 273.0
LITERATURE_SILICA_BED_REFERENCE_MAX_K = 1273.0


def literature_silica_sand_bed_effective_conductivity_w_m_k(
    temperature_k: float,
) -> float:
    """Measured λ_eff(T) reference for a different silica-sand batch.

    Verheijen (2003), TU/e PhD thesis, Eq. 4.41: λ = 0.235 + 3.07e-4*T,
    T in K, for a silica-sand bed with bulk density 1605 kg/m³. This is a
    literature benchmark only, not a property curve for pool-filter sand and
    not an intrinsic particle conductivity. The source reports the fit over
    approximately 273–1273 K; extrapolation is rejected.
    """
    if not isfinite(temperature_k):
        raise ValueError("temperature_k must be finite")
    if not (
        LITERATURE_SILICA_BED_REFERENCE_MIN_K
        <= temperature_k
        <= LITERATURE_SILICA_BED_REFERENCE_MAX_K
    ):
        raise ValueError("temperature is outside the literature reference range")
    return 0.235 + 3.07e-4 * temperature_k


def effective_thermal_conductivity_zbs_w_m_k(
    particle_conductivity_w_m_k: float,
    gas_conductivity_w_m_k: float,
    void_fraction: float,
    *,
    shape_factor: float = ZBS_SPHERE_SHAPE_FACTOR,
) -> float:
    """Return stagnant packed-bed conductivity using the ZBS cell model.

    Inputs are in W/(m K); void_fraction is dimensionless. The default shape
    factor 1.25 is for spherical particles. This model does not include
    forced-flow thermal dispersion, wall effects, or radiation.
    """
    values = (
        particle_conductivity_w_m_k,
        gas_conductivity_w_m_k,
        void_fraction,
        shape_factor,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("ZBS inputs must be finite")
    if particle_conductivity_w_m_k <= 0 or gas_conductivity_w_m_k <= 0:
        raise ValueError("conductivities must be > 0")
    if not 0 < void_fraction < 1:
        raise ValueError("void_fraction must be in (0, 1)")
    if shape_factor <= 0:
        raise ValueError("shape_factor must be > 0")

    b = shape_factor * ((1.0 - void_fraction) / void_fraction) ** ZBS_REFERENCE_EXPONENT
    x = gas_conductivity_w_m_k / particle_conductivity_w_m_k
    denominator = 1.0 - b * x
    if denominator <= 1e-10:
        raise ValueError(
            "ZBS parameter regime is singular or outside this model's "
            "screening range (1 - B*x must be > 1e-10)."
        )

    core_term = (
        (1.0 - x) * b / denominator**2 * log(1.0 / (b * x))
        - (b + 1.0) / 2.0
        - (b - 1.0) / denominator
    )
    conductivity_ratio = (
        1.0
        - sqrt(1.0 - void_fraction)
        + sqrt(1.0 - void_fraction) * 2.0 / denominator * core_term
    )
    result = gas_conductivity_w_m_k * conductivity_ratio
    if not isfinite(result) or result <= 0:
        raise ValueError("ZBS correlation produced a non-positive or non-finite result")
    return result


def radiative_gap_conductivity_w_m_k(
    temperature_1_c: float,
    temperature_2_c: float,
    emissivity_1: float,
    emissivity_2: float,
    gap_length_m: float,
    *,
    view_factor: float = 1.0,
) -> float:
    """Return equivalent conductivity for two diffuse-gray surfaces across a gap.

    This is a pairwise gray-surface screening model. It requires the user to
    provide an effective radiative gap length and view factor; it is not a
    packed-bed radiation correlation by itself.
    """
    values = (
        temperature_1_c,
        temperature_2_c,
        emissivity_1,
        emissivity_2,
        gap_length_m,
        view_factor,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("radiation inputs must be finite")
    if temperature_1_c <= -273.15 or temperature_2_c <= -273.15:
        raise ValueError("surface temperatures must be above absolute zero")
    if not 0 < emissivity_1 <= 1 or not 0 < emissivity_2 <= 1:
        raise ValueError("emissivities must be in (0, 1]")
    if gap_length_m <= 0:
        raise ValueError("gap_length_m must be > 0")
    if not 0 < view_factor <= 1:
        raise ValueError("view_factor must be in (0, 1]")

    temperature_1_k = temperature_1_c + 273.15
    temperature_2_k = temperature_2_c + 273.15
    effective_emissivity = 1.0 / (
        1.0 / emissivity_1 + 1.0 / emissivity_2 - 2.0
        + 1.0 / view_factor
    )
    radiative_h = (
        effective_emissivity
        * STEFAN_BOLTZMANN_W_M2_K4
        * (temperature_1_k + temperature_2_k)
        * (temperature_1_k**2 + temperature_2_k**2)
    )
    result = radiative_h * gap_length_m
    if not isfinite(result) or result < 0:
        raise ValueError("radiative conductivity is non-finite or negative")
    return result


@dataclass(frozen=True)
class PackedBedConductivityResult:
    temperature_c: float
    particle_conductivity_w_m_k: float
    gas_conductivity_w_m_k: float
    effective_conductivity_w_m_k: float
    void_fraction: float
    material_name: str
    material_grade: str
    material_data_quality: str
    air_property_temperature_clamped: bool
    radiative_conductivity_w_m_k: float = 0.0
    radiation_model: str | None = None
    correlation: str = "Zehner-Bauer-Schluender stagnant cell model"


def packed_bed_effective_conductivity_at_temperature(
    particle_curve: SandThermalConductivityCurve,
    temperature_c: float,
    void_fraction: float,
    *,
    pressure_pa: float = REFERENCE_PRESSURE_PA,
    shape_factor: float = ZBS_SPHERE_SHAPE_FACTOR,
    allow_air_temperature_clamp: bool = False,
) -> PackedBedConductivityResult:
    """Evaluate the ZBS stagnant bed conductivity as a function of temperature.

    Particle conductivity comes from the supplied, provenance-labelled
    material curve. Gas conductivity comes from the sourced dry-air table.
    Radiation and forced-flow thermal dispersion are not included.
    """
    if not isfinite(temperature_c):
        raise ValueError("temperature_c must be finite")
    particle_k = particle_curve.thermal_conductivity_w_m_k(temperature_c)
    air = air_properties_at_temperature(
        temperature_c + 273.15,
        pressure_pa=pressure_pa,
        allow_temperature_clamp=allow_air_temperature_clamp,
    )
    effective_k = effective_thermal_conductivity_zbs_w_m_k(
        particle_k,
        air.thermal_conductivity_w_m_k,
        void_fraction,
        shape_factor=shape_factor,
    )
    return PackedBedConductivityResult(
        temperature_c=temperature_c,
        particle_conductivity_w_m_k=particle_k,
        gas_conductivity_w_m_k=air.thermal_conductivity_w_m_k,
        effective_conductivity_w_m_k=effective_k,
        void_fraction=void_fraction,
        material_name=particle_curve.material_name,
        material_grade=particle_curve.material_grade,
        material_data_quality=particle_curve.data_quality,
        air_property_temperature_clamped=air.source_temperature_clamped,
    )



def packed_bed_effective_conductivity_with_radiation_at_temperature(
    particle_curve: SandThermalConductivityCurve,
    temperature_c: float,
    void_fraction: float,
    *,
    radiation_gap_length_m: float,
    grain_emissivity: float,
    radiation_view_factor: float = 1.0,
    pressure_pa: float = REFERENCE_PRESSURE_PA,
    shape_factor: float = ZBS_SPHERE_SHAPE_FACTOR,
) -> PackedBedConductivityResult:
    """Screening sum of stagnant ZBS conduction and explicit gray-gap radiation.

    The radiation gap length and view factor are user-supplied geometric
    assumptions. This is not a homogenized packed-bed radiation correlation
    and must be calibrated or replaced for design-grade work.
    """
    base = packed_bed_effective_conductivity_at_temperature(
        particle_curve,
        temperature_c,
        void_fraction,
        pressure_pa=pressure_pa,
        shape_factor=shape_factor,
    )
    radiative_k = radiative_gap_conductivity_w_m_k(
        temperature_c,
        temperature_c,
        grain_emissivity,
        grain_emissivity,
        radiation_gap_length_m,
        view_factor=radiation_view_factor,
    )
    return replace(
        base,
        effective_conductivity_w_m_k=(
            base.effective_conductivity_w_m_k + radiative_k
        ),
        radiative_conductivity_w_m_k=radiative_k,
        radiation_model="gray-surface gap screening; user-supplied gap length",
    )
