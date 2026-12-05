"""Offline parser for PVGIS 6 typical-meteorological-year JSON responses."""
from __future__ import annotations

import math
import re
from calendar import monthrange
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

_SERIES_FIELDS = {
    "ghi_w_m2": "global_horizontal_irradiance",
    "dhi_w_m2": "diffuse_horizontal_irradiance",
    "dni_w_m2": "direct_normal_irradiance",
    "direct_horizontal_w_m2": "direct_horizontal_irradiance",
    "temperature_c": "dry_bulb_temperature",
    "wind_speed_m_s": "wind_velocity",
    "wind_direction_deg": "wind_direction",
    "pressure_pa": "surface_pressure",
    "downwelling_thermal_radiation_w_m2": "surface_thermal_radiation_downwards",
}
_MONTH_NAMES = ("January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December")


@dataclass(frozen=True)
class PvgisTmy:
    """Normalized TMY; source dates and synthetic chronological dates are separate."""

    source_timestamps_utc: tuple[datetime, ...]
    tmy_timestamps_utc: tuple[datetime, ...]
    ghi_w_m2: tuple[float | None, ...]
    dhi_w_m2: tuple[float | None, ...]
    dni_w_m2: tuple[float | None, ...]
    direct_horizontal_w_m2: tuple[float | None, ...]
    temperature_c: tuple[float | None, ...]
    wind_speed_m_s: tuple[float | None, ...]
    wind_direction_deg: tuple[float | None, ...]
    pressure_pa: tuple[float | None, ...]
    downwelling_thermal_radiation_w_m2: tuple[float | None, ...]
    irradiance_time_offset_seconds: float
    weighting_scheme: str | None
    finkelstein_schafer_method: str | None
    source_years: Mapping[str, int]
    missing_value_indices: Mapping[str, tuple[int, ...]]


def _parse_irradiance_offset(value: Any) -> float:
    """Parse PVGIS MM:SS.s into seconds; this offset is not applied globally."""
    if not isinstance(value, str):
        raise TypeError("PVGIS time_offset must be a MM:SS.s string")
    match = re.fullmatch(r"(-?\d{1,3}):(\d{1,2}(?:\.\d+)?)", value.strip())
    if not match:
        raise ValueError(f"Unsupported PVGIS time_offset format: {value!r}")
    minute_text, seconds = match.group(1), float(match.group(2))
    if seconds >= 60:
        raise ValueError("PVGIS time_offset seconds component must be < 60")
    sign = -1.0 if minute_text.startswith("-") else 1.0
    minutes = abs(int(minute_text))
    return sign * (minutes * 60.0 + seconds)


def _parse_timestamp(value: Any, index: int) -> datetime:
    if not isinstance(value, str):
        raise TypeError(f"timestamp[{index}] must be a string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"Invalid PVGIS timestamp[{index}]: {value!r}") from exc
    # PVGIS documents TMY source timestamps in UTC; naive strings are UTC labels.
    return (parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None
            else parsed.astimezone(timezone.utc))


def _numeric_series(
    container: Mapping[str, Any], key: str, expected: int
) -> tuple[tuple[float | None, ...], tuple[int, ...]]:
    item = container.get(key)
    if item is None:
        raise ValueError(f"PVGIS series {key!r} is missing")
    if not isinstance(item, Mapping):
        raise TypeError(f"PVGIS series {key!r} must be an object")
    values = item.get("values")
    if not isinstance(values, list):
        raise TypeError(f"PVGIS series {key!r} values must be a list")
    if len(values) != expected:
        raise ValueError(f"PVGIS series {key!r} must contain {expected} values")
    result: list[float | None] = []
    missing: list[int] = []
    for index, value in enumerate(values):
        if value is None:
            result.append(None)
            missing.append(index)
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"PVGIS series {key!r} value[{index}] must be numeric or null")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"PVGIS series {key!r} value[{index}] must be finite")
        result.append(number)
    return tuple(result), tuple(missing)

def _validate_tmy_month_blocks(source_times: tuple[datetime, ...]) -> None:
    """Allow PVGIS to switch historical source year at each month boundary."""
    cursor = 0
    for month in range(1, 13):
        count = monthrange(2001, month)[1] * 24  # canonical non-leap TMY
        block = source_times[cursor:cursor + count]
        if len(block) != count:
            raise ValueError(f"PVGIS TMY month {_MONTH_NAMES[month - 1]} has an invalid row count")
        first = block[0]
        if first.month != month or first.day != 1 or first.hour != 0:
            raise ValueError(f"PVGIS TMY month {_MONTH_NAMES[month - 1]} does not start at day 1 00:00")
        source_year = first.year
        for offset, stamp in enumerate(block):
            if stamp != first + timedelta(hours=offset) or stamp.year != source_year:
                raise ValueError(f"PVGIS source timestamps are not hourly within {_MONTH_NAMES[month - 1]}")
        cursor += count
    if cursor != len(source_times):
        raise ValueError("PVGIS TMY has extra or missing rows after December")


def parse_pvgis_tmy(payload: Mapping[str, Any], *, expected_hours: int = 8760) -> PvgisTmy:
    """Validate and normalize PVGIS TMY JSON without making a network request.

    Source timestamps can use a different source year for each selected month.
    They are preserved separately from a synthetic continuous non-leap TMY
    chronology starting 2001-01-01 UTC.
    """
    if not isinstance(payload, Mapping):
        raise TypeError("PVGIS payload must be a JSON object")
    if isinstance(expected_hours, bool) or not isinstance(expected_hours, int):
        raise TypeError("expected_hours must be an integer")
    if expected_hours < 1:
        raise ValueError("expected_hours must be positive")
    container = payload.get("typical_meteorological_year")
    if not isinstance(container, Mapping):
        raise TypeError("PVGIS payload has no typical_meteorological_year object")
    required = tuple(_SERIES_FIELDS.values())
    first = container.get(required[0])
    if first is None:
        raise ValueError("PVGIS GHI series is missing")
    if not isinstance(first, Mapping):
        raise TypeError("PVGIS GHI series must be an object")
    source_times_raw = first.get("time")
    if not isinstance(source_times_raw, list):
        raise TypeError("PVGIS source timestamps must be a list")
    if len(source_times_raw) != expected_hours:
        raise ValueError(f"PVGIS TMY must contain exactly {expected_hours} timestamps")
    source_times = tuple(_parse_timestamp(value, i) for i, value in enumerate(source_times_raw))
    if expected_hours == 8760:
        _validate_tmy_month_blocks(source_times)
    else:
        for index in range(1, len(source_times)):
            previous, current = source_times[index - 1], source_times[index]
            same_month = current.year == previous.year and current.month == previous.month
            next_month = current.month == previous.month % 12 + 1
            if not (same_month and current - previous == timedelta(hours=1)) and not (
                next_month and current.day == 1 and current.hour == 0
            ):
                raise ValueError(f"PVGIS timestamps have an invalid sequence at index {index}")

    for key in required[1:]:
        item = container.get(key)
        if not isinstance(item, Mapping) or item.get("time") != source_times_raw:
            raise ValueError(f"PVGIS series {key!r} timestamps do not match GHI")

    parsed: dict[str, tuple[float | None, ...]] = {}
    missing_indices: dict[str, tuple[int, ...]] = {}
    for field, source_key in _SERIES_FIELDS.items():
        parsed[field], missing_indices[field] = _numeric_series(
            container, source_key, expected_hours
        )
    for field in ("ghi_w_m2", "dhi_w_m2", "dni_w_m2", "direct_horizontal_w_m2",
                  "wind_speed_m_s", "pressure_pa", "downwelling_thermal_radiation_w_m2"):
        if any(value is not None and value < 0 for value in parsed[field]):
            raise ValueError(f"PVGIS series {field!r} cannot contain negative values")
    if any(value is not None and (value < 0 or value > 360)
           for value in parsed["wind_direction_deg"]):
        raise ValueError("PVGIS wind direction must be in [0, 360] degrees")

    raw_years = payload.get("source_years", {})
    if not isinstance(raw_years, Mapping):
        raise TypeError("source_years must be an object")
    source_years: dict[str, int] = {}
    for month, year in raw_years.items():
        if isinstance(year, bool) or not isinstance(year, int):
            raise TypeError(f"source year for {month!r} must be an integer")
        source_years[str(month)] = year
    if expected_hours == 8760:
        for month, year in source_years.items():
            if month in _MONTH_NAMES:
                first_index = sum(monthrange(2001, m)[1] * 24
                                  for m in range(1, _MONTH_NAMES.index(month) + 1))
                if source_times[first_index].year != year:
                    raise ValueError(f"source_years metadata does not match timestamps for {month}")

    canonical_start = datetime(2001, 1, 1, tzinfo=timezone.utc)
    canonical_times = tuple(canonical_start + timedelta(hours=i) for i in range(expected_hours))
    return PvgisTmy(
        source_timestamps_utc=source_times, tmy_timestamps_utc=canonical_times, **parsed,
        irradiance_time_offset_seconds=_parse_irradiance_offset(payload.get("time_offset")),
        weighting_scheme=payload.get("weighting_scheme"),
        finkelstein_schafer_method=payload.get("finkelstein_schafer_method"),
        source_years=source_years,
        missing_value_indices=missing_indices,
    )
