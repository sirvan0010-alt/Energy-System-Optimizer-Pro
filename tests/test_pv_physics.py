import numpy as np
import pandas as pd
import pvlib
import pytest

from datetime import datetime, timezone

from eso.pv import PVSystemSpec, simulate_pv_pvwatts
from eso.pvgis import PvgisTmy


def _tmy(times, ghi, dni, dhi, *, temperature_c=20.0, wind_speed_m_s=1.0, offset_s=0.0):
    count = len(times)
    return PvgisTmy(
        source_timestamps_utc=tuple(times),
        tmy_timestamps_utc=tuple(times),
        ghi_w_m2=tuple(float(value) for value in ghi),
        dhi_w_m2=tuple(float(value) for value in dhi),
        dni_w_m2=tuple(float(value) for value in dni),
        direct_horizontal_w_m2=tuple(float(value) for value in dhi),
        temperature_c=(temperature_c,) * count,
        wind_speed_m_s=(wind_speed_m_s,) * count,
        wind_direction_deg=(180.0,) * count,
        pressure_pa=(101325.0,) * count,
        downwelling_thermal_radiation_w_m2=(300.0,) * count,
        irradiance_time_offset_seconds=offset_s,
        weighting_scheme=None,
        finkelstein_schafer_method=None,
        source_years={},
        missing_value_indices={},
    )


def _spec(**overrides):
    values = {
        "latitude_deg": 49.47,
        "longitude_deg": 17.11,
        "elevation_m": 230.0,
        "dc_capacity_kwp": 10.0,
        "ac_capacity_kw": 10.0,
        "surface_tilt_deg": 0.0,
        "surface_azimuth_deg": 180.0,
        "gamma_pdc_per_c": 0.0,
        "inverter_efficiency_nominal": 1.0,
        "inverter_efficiency_reference": 1.0,
        "dc_system_loss_fraction": 0.0,
    }
    values.update(overrides)
    return PVSystemSpec(**values)


def test_horizontal_plane_poa_matches_ghi_identity():
    times = pd.date_range("2001-03-20 10:00", periods=3, freq="h", tz="UTC")
    solar = pvlib.solarposition.get_solarposition(
        times, latitude=49.47, longitude=17.11, method="nrel_numpy"
    )
    dni = np.full(3, 800.0)
    dhi = np.full(3, 100.0)
    ghi = dni * np.cos(np.deg2rad(solar["apparent_zenith"].to_numpy())) + dhi
    result = simulate_pv_pvwatts(_tmy(times, ghi, dni, dhi), _spec())
    assert result.hourly["poa_global_w_m2"].to_numpy() == pytest.approx(
        ghi, abs=1e-6
    )


def test_zero_irradiance_noct_model_returns_ambient_temperature_at_night():
    times = pd.date_range("2001-12-21 00:00", periods=3, freq="h", tz="UTC")
    zeros = np.zeros(3)
    result = simulate_pv_pvwatts(
        _tmy(times, zeros, zeros, zeros, temperature_c=5.0),
        _spec(transposition_model="perez", temperature_model="noct_sam"),
    )
    assert result.hourly["poa_global_w_m2"].to_numpy() == pytest.approx(zeros)
    assert result.hourly["cell_temperature_c"].to_numpy() == pytest.approx(
        [5.0, 5.0, 5.0]
    )
    assert result.hourly["ac_power_w"].to_numpy() == pytest.approx(zeros)
