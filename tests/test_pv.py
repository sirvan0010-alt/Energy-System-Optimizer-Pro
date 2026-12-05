import json
from pathlib import Path

import pandas as pd
import pytest

from eso.pv import PVSystemSpec, simulate_pv_pvwatts
from eso.pvgis import parse_pvgis_tmy


def _era5_tmy():
    root = Path(__file__).resolve().parents[1]
    archive = root / "data" / "reference" / "pvgis_tmy_prostejov_era5_2026-12-05"
    raw = "".join(
        path.read_text(encoding="utf-8")
        for path in sorted(archive.glob("raw_response.json.part*"))
    )
    return parse_pvgis_tmy(json.loads(raw))


def _spec(**overrides):
    values = {
        "latitude_deg": 49.47,
        "longitude_deg": 17.11,
        "elevation_m": 230.0,
        "dc_capacity_kwp": 5.0,
        "ac_capacity_kw": 4.1667,
        "surface_tilt_deg": 35.0,
        "surface_azimuth_deg": 180.0,
    }
    values.update(overrides)
    return PVSystemSpec(**values)


def test_pvwatts_simulation_runs_on_archived_era5_tmy():
    result = simulate_pv_pvwatts(_era5_tmy(), _spec())
    assert len(result.hourly) == 8760
    assert 2500 < result.annual_ac_energy_kwh < 7500
    assert 500 < result.specific_yield_kwh_per_kwp < 1500
    assert result.ac_capacity_factor > 0
    assert result.pvlib_version == "0.16.1"
    assert result.hourly["ac_power_w"].min() >= 0
    assert result.hourly["ac_power_w"].max() <= 4166.7 + 1e-6
    assert result.hourly["clipped"].sum() == result.clipped_hours
    assert result.hourly["ac_energy_kwh"].sum() == pytest.approx(
        result.annual_ac_energy_kwh
    )


def test_irradiance_offset_changes_only_irradiance_solar_timestamp():
    tmy = _era5_tmy()
    result = simulate_pv_pvwatts(tmy, _spec())
    first = result.hourly.iloc[0]
    assert first["source_timestamp_utc"] == tmy.source_timestamps_utc[0]
    assert first["irradiance_timestamp_utc"] == tmy.tmy_timestamps_utc[0] - pd.Timedelta(
        minutes=30
    )


def test_pv_model_rejects_missing_irradiance_instead_of_imputing():
    from dataclasses import replace

    tmy = _era5_tmy()
    incomplete = replace(
        tmy,
        ghi_w_m2=(None,) + tmy.ghi_w_m2[1:],
        missing_value_indices={"ghi_w_m2": (0,)},
    )
    with pytest.raises(ValueError, match="complete GHI"):
        simulate_pv_pvwatts(incomplete, _spec())


def test_pv_spec_rejects_invalid_capacity_and_orientation():
    with pytest.raises(ValueError, match="capacities"):
        _spec(dc_capacity_kwp=0)
    with pytest.raises(ValueError, match="surface_tilt"):
        _spec(surface_tilt_deg=91)


def test_pvwatts_sam_aligned_perez_and_noct_temperature_variant():
    spec = _spec(
        transposition_model="perez",
        temperature_model="noct_sam",
        noct_c=49.0,
        module_efficiency=0.19,
        transmittance_absorptance=0.9,
        array_height=1,
        mount_standoff_inches=4.0,
    )
    result = simulate_pv_pvwatts(_era5_tmy(), spec)
    assert 2500 < result.annual_ac_energy_kwh < 7500
    assert result.hourly["cell_temperature_c"].notna().all()
