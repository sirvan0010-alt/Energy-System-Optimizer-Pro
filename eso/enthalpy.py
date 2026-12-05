"""Temperature-dependent enthalpy models and traceable heat-capacity data.

The NIST table is for a high-purity alpha-quartz reference specimen, not a
certificate for an arbitrary commercial sand. It is therefore exposed as a
quartz proxy model, with the provenance kept attached to every point.
"""
from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass
from itertools import pairwise
from math import isfinite

QUARTZ_MOLAR_MASS_KG_MOL = 0.0600843
REFERENCE_TEMPERATURE_K = 293.15

# NIST SRD 30, record Z00778, Hemingway (1987), calorimetry.
# Values are transcribed from the published table; repeated temperatures from
# separate series are averaged during curve construction. Temperature in K,
# specific heat in J/(kg K), source series retained for audit.
_NIST_ROWS = (
    (340.3, 811.9, 1), (350.1, 823.5, 1), (359.9, 836.2, 1),
    (369.6, 847.6, 1), (379.4, 860.1, 1), (389.2, 872.3, 1),
    (399.0, 883.1, 1), (408.8, 894.7, 1), (418.6, 906.1, 1),
    (428.4, 917.0, 1), (438.3, 927.4, 1), (448.3, 937.0, 1),
    (458.3, 946.3, 1), (468.2, 958.0, 1), (478.2, 970.0, 1),
    (488.1, 980.0, 1), (498.1, 990.9, 1), (508.0, 1001.6, 1),
    (518.0, 1014.1, 1), (527.9, 1027.9, 1), (537.9, 1036.2, 1),
    (546.9, 1047.4, 1),
    (528.5, 1029.1, 2), (538.4, 1031.9, 2), (548.4, 1034.7, 2),
    (558.3, 1043.2, 2), (568.3, 1056.2, 2), (578.2, 1064.2, 2),
    (588.1, 1072.5, 2), (597.1, 1079.8, 2),
    (537.9, 1032.4, 3), (547.8, 1040.2, 3), (557.8, 1047.5, 3),
    (567.8, 1057.0, 3), (577.7, 1064.5, 3), (587.7, 1073.8, 3),
    (596.6, 1083.1, 3),
    (797.7, 1237.6, 4), (807.7, 1250.6, 4), (817.6, 1283.9, 4),
    (827.6, 1323.3, 4), (837.5, 1417.0, 4), (845.4, 3927.8, 4),
    (587.7, 1077.5, 5), (597.6, 1085.0, 5), (607.6, 1089.3, 5),
    (617.5, 1098.5, 5), (627.5, 1103.1, 5), (637.4, 1110.8, 5),
    (647.4, 1117.4, 5), (657.4, 1124.1, 5), (667.3, 1134.9, 5),
    (677.3, 1141.7, 5), (687.2, 1150.4, 5), (696.2, 1158.5, 5),
    (587.7, 1080.6, 6), (597.6, 1088.0, 6), (607.6, 1092.6, 6),
    (617.5, 1099.8, 6), (627.5, 1105.6, 6), (637.4, 1112.4, 6),
    (647.4, 1116.1, 6), (657.4, 1125.1, 6), (667.3, 1135.4, 6),
    (677.3, 1145.4, 6), (687.2, 1153.7, 6), (696.2, 1157.5, 6),
    (687.2, 1159.0, 7), (697.2, 1161.5, 7),
    (717.1, 1169.5, 8), (727.0, 1178.8, 8), (737.0, 1188.8, 8),
    (745.7, 1191.2, 8),
    (746.9, 1191.3, 9), (756.9, 1195.2, 9), (766.9, 1209.0, 9),
    (776.8, 1208.8, 9), (786.8, 1221.6, 9),
    (796.7, 1231.3, 10), (806.7, 1245.3, 10), (816.6, 1279.9, 10),
    (826.6, 1320.1, 10),
    (816.1, 1286.9, 11), (821.1, 1288.4, 11), (826.1, 1310.3, 11),
    (831.0, 1339.1, 11), (836.0, 1375.1, 11), (838.5, 1431.0, 11),
    (840.9, 1470.1, 11), (841.9, 1506.5, 11), (842.9, 1546.7, 11),
    (843.9, 1662.8, 11), (844.9, 3100.6, 11), (845.9, 4693.4, 11),
    (846.9, 1942.3, 11), (847.9, 1275.0, 11), (848.9, 1191.8, 11),
    (850.9, 1173.4, 11), (855.5, 1154.4, 11), (860.1, 1139.7, 11),
    (865.1, 1141.1, 11), (873.7, 1139.1, 11),
    (864.7, 1147.7, 12), (874.4, 1133.1, 12), (884.0, 1147.7, 12),
    (892.7, 1152.5, 12),
    (865.2, 1138.4, 13), (874.9, 1142.1, 13),
    (796.7, 1231.1, 14), (806.7, 1245.1, 14), (816.6, 1279.4, 14),
    (826.6, 1320.0, 14),
    (913.5, 1136.6, 15), (932.8, 1136.9, 15), (941.5, 1142.4, 15),
    (913.5, 1138.6, 16), (923.1, 1142.9, 16), (932.8, 1135.6, 16),
    (941.5, 1148.7, 16), (989.6, 1152.5, 17),
)

NIST_SOURCE = (
    "NIST Structural Ceramics Database, SRD 30, citation Z00778; "
    "B.S. Hemingway, American Mineralogist 72 (1987), 273–279; "
    "calorimetry on NBS SRM 1654 alpha-quartz."
)
NIST_SOURCE_URL = "https://srdata.nist.gov/CeramicDataPortal/Scd/Z00778"
NIST_DATA_STATUS = "measured_reference_quartz"


def _shomate_cp_j_kg_k(temperature_k: float) -> float:
    """NIST-JANAF Shomate baseline; used only outside the tabulated range."""
    t = temperature_k / 1000.0
    if temperature_k < 847.0:
        a, b, c, d, e = -6.076591, 251.6755, -324.7964, 168.5604, 0.002548
    else:
        a, b, c, d, e = 58.75340, 10.27925, -0.131384, 0.025210, 0.025601
    cp_molar = a + b * t + c * t**2 + d * t**3 + e / t**2
    return cp_molar / QUARTZ_MOLAR_MASS_KG_MOL


def _build_curve() -> tuple[tuple[float, ...], tuple[float, ...]]:
    grouped: dict[float, list[float]] = {}
    for temperature, cp, _series in _NIST_ROWS:
        grouped.setdefault(temperature, []).append(cp)
    temperatures = tuple(sorted(grouped))
    values = tuple(sum(grouped[t]) / len(grouped[t]) for t in temperatures)
    return temperatures, values


_NIST_TEMPERATURES_K, _NIST_CP_J_KG_K = _build_curve()


@dataclass(frozen=True)
class HeatCapacityDatum:
    temperature_k: float
    specific_heat_j_kg_k: float
    source_series: tuple[int, ...]
    status: str = NIST_DATA_STATUS


def nist_quartz_data() -> tuple[HeatCapacityDatum, ...]:
    """Return all tabulated points, retaining original NIST series numbers."""
    return tuple(
        HeatCapacityDatum(t, cp, tuple(sorted({
            series for temp, _value, series in _NIST_ROWS if temp == t
        })))
        for t, cp in zip(_NIST_TEMPERATURES_K, _NIST_CP_J_KG_K)
    )


def quartz_specific_heat_j_kg_k(temperature_c: float) -> float:
    """Specific heat of reference quartz, interpolated from NIST calorimetry.

    Below the first tabulated point and above the last one, the JANAF Shomate
    baseline is used and is explicitly an extrapolated/reference estimate.
    """
    if not isfinite(temperature_c):
        raise ValueError("temperature_c must be finite")
    temperature_k = temperature_c + 273.15
    if temperature_k <= 0:
        raise ValueError("temperature must be above absolute zero")
    if temperature_k < _NIST_TEMPERATURES_K[0] or temperature_k > _NIST_TEMPERATURES_K[-1]:
        return _shomate_cp_j_kg_k(temperature_k)
    i = bisect_left(_NIST_TEMPERATURES_K, temperature_k)
    if i == 0:
        return _NIST_CP_J_KG_K[0]
    if i == len(_NIST_TEMPERATURES_K):
        return _NIST_CP_J_KG_K[-1]
    t0, t1 = _NIST_TEMPERATURES_K[i - 1], _NIST_TEMPERATURES_K[i]
    cp0, cp1 = _NIST_CP_J_KG_K[i - 1], _NIST_CP_J_KG_K[i]
    if temperature_k == t1:
        return cp1
    fraction = (temperature_k - t0) / (t1 - t0)
    return cp0 + fraction * (cp1 - cp0)


def quartz_enthalpy_j_kg(temperature_c: float, reference_temperature_c: float = 20.0) -> float:
    """Specific enthalpy difference from reference, integrating cp(T).

    Integration is exact for the piecewise-linear tabulated segment. Outside
    that segment, a 1 K composite trapezoid integrates the JANAF baseline.
    """
    if not isfinite(temperature_c) or not isfinite(reference_temperature_c):
        raise ValueError("temperatures must be finite")
    target_k = temperature_c + 273.15
    reference_k = reference_temperature_c + 273.15
    if target_k <= 0 or reference_k <= 0:
        raise ValueError("temperatures must be above absolute zero")
    if target_k == reference_k:
        return 0.0
    sign = 1.0
    low, high = reference_k, target_k
    if high < low:
        low, high = high, low
        sign = -1.0
    knots = [low]
    knots.extend(t for t in _NIST_TEMPERATURES_K if low < t < high)
    knots.append(high)
    total = 0.0
    for a, b in pairwise(knots):
        # A knot-free interval outside the measured table is subdivided to
        # integrate the smooth Shomate expression accurately.
        pieces = max(1, int((b - a) / 1.0) + 1) if (
            a < _NIST_TEMPERATURES_K[0] or b > _NIST_TEMPERATURES_K[-1]
        ) else 1
        step = (b - a) / pieces
        for index in range(pieces):
            ta = a + index * step
            tb = ta + step
            cpa = quartz_specific_heat_j_kg_k(ta - 273.15)
            cpb = quartz_specific_heat_j_kg_k(tb - 273.15)
            total += 0.5 * (cpa + cpb) * (tb - ta)
    return sign * total


def quartz_temperature_from_enthalpy_c(
    enthalpy_j_kg: float,
    reference_temperature_c: float = 20.0,
    *,
    lower_temperature_c: float = -20.0,
    upper_temperature_c: float = 1400.0,
) -> float:
    """Invert quartz_enthalpy_j_kg with a bounded bisection solve."""
    if not isfinite(enthalpy_j_kg):
        raise ValueError("enthalpy_j_kg must be finite")
    low_h = quartz_enthalpy_j_kg(lower_temperature_c, reference_temperature_c)
    high_h = quartz_enthalpy_j_kg(upper_temperature_c, reference_temperature_c)
    if not low_h <= enthalpy_j_kg <= high_h:
        raise ValueError("enthalpy is outside the supported inversion temperature range")
    low, high = lower_temperature_c, upper_temperature_c
    for _ in range(80):
        mid = (low + high) / 2.0
        mid_h = quartz_enthalpy_j_kg(mid, reference_temperature_c)
        if mid_h < enthalpy_j_kg:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def quartz_data_provenance(temperature_c: float) -> str:
    """Return a machine-readable provenance class for a requested temperature."""
    temperature_k = temperature_c + 273.15
    if _NIST_TEMPERATURES_K[0] <= temperature_k <= _NIST_TEMPERATURES_K[-1]:
        return "measured_reference_quartz_interpolated"
    return "jan af_shomate_reference_estimate".replace(" ", "")
