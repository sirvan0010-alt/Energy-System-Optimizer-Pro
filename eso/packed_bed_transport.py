"""Axial dispersion and optically thick radiation screening correlations.

The solid-phase axial conductivity is an explicit user/lab input. It is not
silently equated to the radial stagnant-bed ZBS conductivity. The gas-phase
axial dispersion relation is the Ismail–Stuginsky form reported in the packed
bed effective-conductivity review; verify its Reynolds-number convention and
range before design use. Rosseland radiation is valid only for optically thick
media and requires a measured/evaluated Rosseland extinction coefficient.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

STEFAN_BOLTZMANN_W_M2_K4 = 5.670374419e-8


@dataclass(frozen=True)
class AxialTransportConductivity:
    solid_axial_w_m_k: float
    gas_axial_w_m_k: float
    radiative_w_m_k: float
    total_axial_w_m_k: float
    radiation_model: str
    gas_axial_model: str = "piecewise_fluid_phase"


def wakao_kagei_axial_gas_conductivity_w_m_k(
    gas_thermal_conductivity_w_m_k: float,
    particle_reynolds_number: float,
    prandtl_number: float,
) -> float:
    """Wakao–Kagei packed-bed axial gas dispersion: kg*(7 + 0.5*Re*Pr)."""
    values = (
        gas_thermal_conductivity_w_m_k,
        particle_reynolds_number,
        prandtl_number,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("Wakao–Kagei inputs must be finite")
    if gas_thermal_conductivity_w_m_k <= 0 or particle_reynolds_number < 0 or prandtl_number <= 0:
        raise ValueError("kg and Pr must be > 0 and Re must be >= 0")
    return gas_thermal_conductivity_w_m_k * (
        7.0 + 0.5 * particle_reynolds_number * prandtl_number
    )


def calculate_wakao_kagei_axial_transport(
    *,
    gas_thermal_conductivity_w_m_k: float,
    particle_reynolds_number: float,
    prandtl_number: float,
    solid_axial_conductivity_w_m_k: float,
    mean_temperature_k: float,
    rosseland_extinction_coefficient_m_inv: float | None = None,
    optically_thick_assumption_confirmed: bool = False,
) -> AxialTransportConductivity:
    """Combine measured solid axial conduction with Wakao–Kagei gas dispersion."""
    values = (
        gas_thermal_conductivity_w_m_k,
        particle_reynolds_number,
        prandtl_number,
        solid_axial_conductivity_w_m_k,
        mean_temperature_k,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("Axial transport inputs must be finite")
    if solid_axial_conductivity_w_m_k < 0 or mean_temperature_k <= 0:
        raise ValueError("Solid axial conductivity must be >= 0 and T must be > 0")
    gas_axial = wakao_kagei_axial_gas_conductivity_w_m_k(
        gas_thermal_conductivity_w_m_k,
        particle_reynolds_number,
        prandtl_number,
    )
    radiative = 0.0
    radiation_model = "disabled"
    if rosseland_extinction_coefficient_m_inv is not None:
        if not optically_thick_assumption_confirmed:
            raise ValueError(
                "Rosseland radiation requires explicit confirmation of the "
                "optically thick assumption"
            )
        radiative = rosseland_radiative_conductivity_w_m_k(
            mean_temperature_k, rosseland_extinction_coefficient_m_inv
        )
        radiation_model = "rosseland_optically_thick_screening"
    elif optically_thick_assumption_confirmed:
        raise ValueError("An extinction coefficient is required when radiation is enabled")
    return AxialTransportConductivity(
        solid_axial_w_m_k=solid_axial_conductivity_w_m_k,
        gas_axial_w_m_k=gas_axial,
        radiative_w_m_k=radiative,
        total_axial_w_m_k=solid_axial_conductivity_w_m_k + gas_axial + radiative,
        radiation_model=radiation_model,
        gas_axial_model="Wakao-Kagei-1982: kg*(7 + 0.5*Re*Pr)",
    )


def rosseland_radiative_conductivity_w_m_k(
    mean_temperature_k: float,
    rosseland_extinction_coefficient_m_inv: float,
) -> float:
    """Return k_rad = 16 sigma T^3 / (3 beta_R), optically thick limit."""
    if (
        not isfinite(mean_temperature_k)
        or mean_temperature_k <= 0
        or not isfinite(rosseland_extinction_coefficient_m_inv)
        or rosseland_extinction_coefficient_m_inv <= 0
    ):
        raise ValueError("Temperature and Rosseland extinction must be finite and > 0")
    return (
        16.0 * STEFAN_BOLTZMANN_W_M2_K4 * mean_temperature_k**3
        / (3.0 * rosseland_extinction_coefficient_m_inv)
    )


def calculate_axial_transport_conductivity(
    *,
    mean_temperature_k: float,
    particle_reynolds_number: float,
    prandtl_number: float,
    gas_thermal_conductivity_w_m_k: float,
    void_fraction: float,
    solid_axial_conductivity_w_m_k: float,
    rosseland_extinction_coefficient_m_inv: float | None = None,
    optically_thick_assumption_confirmed: bool = False,
) -> AxialTransportConductivity:
    """Combine solid conduction, gas axial dispersion and optional radiation.

    For Re <= 0.8, k_g,ax = 0.7 epsilon k_g. For Re > 0.8,
    k_g,ax = 0.5 Pr Re k_g. The Rosseland term is deliberately opt-in.
    """
    values = (
        mean_temperature_k,
        particle_reynolds_number,
        prandtl_number,
        gas_thermal_conductivity_w_m_k,
        void_fraction,
        solid_axial_conductivity_w_m_k,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("Axial transport inputs must be finite")
    if mean_temperature_k <= 0 or particle_reynolds_number < 0:
        raise ValueError("Temperature must be > 0 and Re must be >= 0")
    if prandtl_number <= 0 or gas_thermal_conductivity_w_m_k <= 0:
        raise ValueError("Pr and gas conductivity must be > 0")
    if not 0 < void_fraction < 1 or solid_axial_conductivity_w_m_k < 0:
        raise ValueError("Void fraction must be in (0,1), solid k must be >= 0")
    gas_axial = (
        0.7 * void_fraction * gas_thermal_conductivity_w_m_k
        if particle_reynolds_number <= 0.8
        else 0.5 * prandtl_number * particle_reynolds_number
        * gas_thermal_conductivity_w_m_k
    )
    radiative = 0.0
    radiation_model = "disabled"
    if rosseland_extinction_coefficient_m_inv is not None:
        if not optically_thick_assumption_confirmed:
            raise ValueError(
                "Rosseland radiation requires explicit confirmation of the "
                "optically thick assumption"
            )
        radiative = rosseland_radiative_conductivity_w_m_k(
            mean_temperature_k, rosseland_extinction_coefficient_m_inv
        )
        radiation_model = "rosseland_optically_thick_screening"
    elif optically_thick_assumption_confirmed:
        raise ValueError("An extinction coefficient is required when radiation is enabled")
    return AxialTransportConductivity(
        solid_axial_w_m_k=solid_axial_conductivity_w_m_k,
        gas_axial_w_m_k=gas_axial,
        radiative_w_m_k=radiative,
        total_axial_w_m_k=solid_axial_conductivity_w_m_k + gas_axial + radiative,
        radiation_model=radiation_model,
    )
