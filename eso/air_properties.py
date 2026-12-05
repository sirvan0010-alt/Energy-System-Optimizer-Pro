"""Temperature-dependent dry-air properties for packed-bed screening models.

Reference data: Natural Resources Canada / CanmetENERGY, Transport Canada
report TP 15499E (2021), Appendix B, Table B.1, at atmospheric pressure.
The tabulated range is 300--1200 K. Values outside that range are clamped
only when explicitly allowed and are flagged in the returned object.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

REFERENCE_PRESSURE_PA = 101_325.0
REFERENCE_TEMPERATURE_K = 300.0
REFERENCE_URL = (
    "https://publications.gc.ca/collections/collection_2023/tc/"
    "T44-3-26-2021-1-eng.pdf"
)

# T [K], rho [kg/m3], cp [J/(kg K)], mu [Pa s], k [W/(m K)].
# Source: NRCan/CanmetENERGY TP 15499E (2021), Appendix B, Table B.1.
_AIR_TABLE = (
    (300.0, 1.1774, 1005.7, 1.85e-5, 0.02624),
    (350.0, 0.9980, 1009.0, 2.08e-5, 0.03003),
    (400.0, 0.8826, 1014.0, 2.29e-5, 0.03365),
    (450.0, 0.7833, 1020.7, 2.48e-5, 0.03707),
    (500.0, 0.7048, 1029.5, 2.67e-5, 0.04038),
    (550.0, 0.6423, 1039.2, 2.85e-5, 0.04360),
    (600.0, 0.5879, 1055.1, 3.02e-5, 0.04659),
    (650.0, 0.5430, 1063.5, 3.18e-5, 0.04953),
    (700.0, 0.5030, 1075.2, 3.33e-5, 0.05230),
    (750.0, 0.4709, 1085.6, 3.48e-5, 0.05509),
    (800.0, 0.4405, 1097.8, 3.63e-5, 0.05779),
    (850.0, 0.4149, 1109.5, 3.77e-5, 0.06028),
    (900.0, 0.3925, 1121.2, 3.90e-5, 0.06279),
    (950.0, 0.3716, 1132.1, 4.02e-5, 0.06525),
    (1000.0, 0.3524, 1141.7, 4.15e-5, 0.06752),
    (1100.0, 0.3204, 1160.0, 4.44e-5, 0.07320),
    (1200.0, 0.2947, 1179.0, 4.69e-5, 0.07820),
)


@dataclass(frozen=True)
class AirProperties:
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    specific_heat_j_kg_k: float
    dynamic_viscosity_pa_s: float
    thermal_conductivity_w_m_k: float
    source_temperature_clamped: bool
    source_reference: str = REFERENCE_URL


def air_properties_at_temperature(
    temperature_k: float,
    pressure_pa: float = REFERENCE_PRESSURE_PA,
    *,
    allow_temperature_clamp: bool = False,
) -> AirProperties:
    """Interpolate dry-air properties; never silently extrapolate the source table.

    Density is pressure-adjusted using the ideal-gas proportionality at fixed
    temperature. cp, viscosity and conductivity remain at the tabulated
    atmospheric-pressure values; pressure corrections for dense gas are not
    represented by this screening model.
    """
    if not isfinite(temperature_k) or temperature_k <= 0:
        raise ValueError("temperature_k must be finite and > 0")
    if not isfinite(pressure_pa) or pressure_pa <= 0:
        raise ValueError("pressure_pa must be finite and > 0")

    minimum_k = _AIR_TABLE[0][0]
    maximum_k = _AIR_TABLE[-1][0]
    clamped = temperature_k < minimum_k or temperature_k > maximum_k
    if clamped and not allow_temperature_clamp:
        raise ValueError(
            f"Air property table covers {minimum_k:g}–{maximum_k:g} K; "
            "enable explicit clamping or provide a different property source."
        )
    evaluation_k = min(max(temperature_k, minimum_k), maximum_k)

    lower = _AIR_TABLE[0]
    upper = _AIR_TABLE[-1]
    for left, right in zip(_AIR_TABLE, _AIR_TABLE[1:]):
        if left[0] <= evaluation_k <= right[0]:
            lower, upper = left, right
            break

    fraction = (
        0.0 if upper[0] == lower[0]
        else (evaluation_k - lower[0]) / (upper[0] - lower[0])
    )
    interpolated = tuple(
        a + fraction * (b - a) for a, b in zip(lower[1:], upper[1:])
    )
    density_ref, cp, viscosity, conductivity = interpolated
    return AirProperties(
        temperature_k=evaluation_k,
        pressure_pa=pressure_pa,
        density_kg_m3=density_ref * pressure_pa / REFERENCE_PRESSURE_PA,
        specific_heat_j_kg_k=cp,
        dynamic_viscosity_pa_s=viscosity,
        thermal_conductivity_w_m_k=conductivity,
        source_temperature_clamped=clamped,
    )
