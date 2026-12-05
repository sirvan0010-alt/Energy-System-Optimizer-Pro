import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from eso.pvgis import parse_pvgis_tmy


def payload(times=None):
    if times is None:
        times = ["2015-01-31 22:00:00", "2015-01-31 23:00:00", "2016-02-01 00:00:00"]
    names = {
        "global_horizontal_irradiance": [0.0, 100.0, 200.0],
        "diffuse_horizontal_irradiance": [0.0, 40.0, 70.0],
        "direct_normal_irradiance": [0.0, 150.0, 300.0],
        "direct_horizontal_irradiance": [0.0, 60.0, 120.0],
        "dry_bulb_temperature": [-2.0, 1.0, 3.0],
        "wind_velocity": [1.0, 2.0, 3.0],
        "wind_direction": [0.0, 180.0, 360.0],
        "surface_pressure": [99000.0, 99100.0, 99200.0],
        "surface_thermal_radiation_downwards": [250.0, 260.0, 270.0],
    }
    return {
        "time_offset": "10:50.6",
        "weighting_scheme": "ISO-TMY",
        "finkelstein_schafer_method": "ISO-15927-4-ECDF",
        "source_years": {"January": 2015, "February": 2016},
        "typical_meteorological_year": {
            name: {"time": list(times), "values": values}
            for name, values in names.items()
        },
    }


def test_source_month_year_switch_and_offset_are_preserved_separately():
    result = parse_pvgis_tmy(payload(), expected_hours=3)
    assert result.source_timestamps_utc[0] == datetime(2015, 1, 31, 22, tzinfo=timezone.utc)
    assert result.source_timestamps_utc[-1] == datetime(2016, 2, 1, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[0] == datetime(2001, 1, 1, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[-1] == datetime(2001, 1, 1, 2, tzinfo=timezone.utc)
    assert result.ghi_w_m2 == (0.0, 100.0, 200.0)
    assert result.temperature_c == (-2.0, 1.0, 3.0)
    assert result.irradiance_time_offset_seconds == pytest.approx(650.6)


def test_rejects_missing_or_misaligned_series():
    data = payload()
    del data["typical_meteorological_year"]["wind_velocity"]
    with pytest.raises(ValueError, match="wind_velocity"):
        parse_pvgis_tmy(data, expected_hours=3)
    data = payload()
    data["typical_meteorological_year"]["wind_velocity"]["time"][1] = "2015-01-31 21:00:00"
    with pytest.raises(ValueError, match="timestamps"):
        parse_pvgis_tmy(data, expected_hours=3)


def test_rejects_invalid_month_transition():
    data = payload(times=["2015-01-31 22:00:00", "2015-01-31 23:00:00", "2016-02-01 01:00:00"])
    for series in data["typical_meteorological_year"].values():
        series["time"] = list(data["typical_meteorological_year"]["global_horizontal_irradiance"]["time"])
    with pytest.raises(ValueError, match="sequence"):
        parse_pvgis_tmy(data, expected_hours=3)


def test_rejects_non_finite_and_physically_invalid_values():
    data = payload()
    data["typical_meteorological_year"]["global_horizontal_irradiance"]["values"][1] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        parse_pvgis_tmy(data, expected_hours=3)
    data = payload()
    data["typical_meteorological_year"]["wind_velocity"]["values"][1] = -1
    with pytest.raises(ValueError, match="negative"):
        parse_pvgis_tmy(data, expected_hours=3)


def test_preserves_missing_values_and_reports_quality_indices():
    data = payload()
    data["typical_meteorological_year"]["global_horizontal_irradiance"]["values"][1] = None
    data["typical_meteorological_year"]["diffuse_horizontal_irradiance"]["values"][1] = None
    result = parse_pvgis_tmy(data, expected_hours=3)
    assert result.ghi_w_m2[1] is None
    assert result.dhi_w_m2[1] is None
    assert result.missing_value_indices["ghi_w_m2"] == (1,)
    assert result.missing_value_indices["dhi_w_m2"] == (1,)
    assert result.missing_value_indices["wind_speed_m_s"] == ()


def test_rejects_nonstandard_tmy_length_by_default():
    with pytest.raises(ValueError, match="8760"):
        parse_pvgis_tmy(payload())


def test_rejects_invalid_time_offset():
    data = payload()
    data["time_offset"] = "10:70.0"
    with pytest.raises(ValueError, match="seconds"):
        parse_pvgis_tmy(data, expected_hours=3)


def test_archived_prostejov_pvgis_fixture_roundtrips_and_hashes():
    root = Path(__file__).resolve().parents[1]
    archive = root / "data" / "reference" / "pvgis_tmy_prostejov_2026-12-05"
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    parts = sorted(archive.glob("raw_response.json.part*"))
    assert len(parts) == manifest["archive_parts"] == 5
    raw = "".join(part.read_text(encoding="utf-8") for part in parts)
    assert len(raw) == manifest["payload_characters"]
    assert hashlib.sha256(raw.encode("utf-8")).hexdigest() == manifest["raw_payload_sha256"]

    result = parse_pvgis_tmy(json.loads(raw))
    assert len(result.source_timestamps_utc) == 8760
    assert result.source_timestamps_utc[0] == datetime(2015, 1, 1, tzinfo=timezone.utc)
    assert result.source_timestamps_utc[-1] == datetime(2024, 12, 31, 23, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[0] == datetime(2001, 1, 1, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[-1] == datetime(2001, 12, 31, 23, tzinfo=timezone.utc)
    assert result.source_years["February"] == 2016
    assert len(result.missing_value_indices["ghi_w_m2"]) == 23
    assert len(result.missing_value_indices["dhi_w_m2"]) == 23
    assert len(result.missing_value_indices["direct_horizontal_w_m2"]) == 23
    assert result.missing_value_indices["dni_w_m2"] == ()
    assert result.irradiance_time_offset_seconds == pytest.approx(650.6)


def test_rejects_wrong_input_types_with_type_error():
    with pytest.raises(TypeError, match="JSON object"):
        parse_pvgis_tmy(None)
    with pytest.raises(TypeError, match="expected_hours"):
        parse_pvgis_tmy(payload(), expected_hours="3")
    data = payload()
    data["typical_meteorological_year"]["global_horizontal_irradiance"]["time"][0] = 123
    with pytest.raises(TypeError, match="timestamp"):
        parse_pvgis_tmy(data, expected_hours=3)


def test_parses_negative_era5_time_offset():
    data = payload()
    data["time_offset"] = "-30:00.0"
    result = parse_pvgis_tmy(data, expected_hours=3)
    assert result.irradiance_time_offset_seconds == pytest.approx(-1800.0)


def test_archived_prostejov_era5_fixture_roundtrips_and_hashes():
    root = Path(__file__).resolve().parents[1]
    archive = root / "data" / "reference" / "pvgis_tmy_prostejov_era5_2026-12-05"
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    parts = sorted(archive.glob("raw_response.json.part*"))
    assert len(parts) == manifest["archive_parts"] == 5
    raw = "".join(part.read_text(encoding="utf-8") for part in parts)
    assert len(raw) == manifest["payload_characters"]
    assert hashlib.sha256(raw.encode("utf-8")).hexdigest() == manifest["raw_payload_sha256"]

    result = parse_pvgis_tmy(json.loads(raw))
    assert len(result.source_timestamps_utc) == 8760
    assert result.source_timestamps_utc[0] == datetime(2021, 1, 1, tzinfo=timezone.utc)
    assert result.source_timestamps_utc[-1] == datetime(2019, 12, 31, 23, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[0] == datetime(2001, 1, 1, tzinfo=timezone.utc)
    assert result.tmy_timestamps_utc[-1] == datetime(2001, 12, 31, 23, tzinfo=timezone.utc)
    assert result.source_years["February"] == 2023
    assert result.irradiance_time_offset_seconds == pytest.approx(-1800.0)
    assert all(not indices for indices in result.missing_value_indices.values())
