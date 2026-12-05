"""PV generation model backed by pvlib (PVWatts DC and inverter models)."""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
import pvlib

from eso.pvgis import PvgisTmy


@dataclass(frozen=True)
class PVSystemSpec:
    """Fixed-plane PVWatts screening configuration; powers are nameplate kW."""

    latitude_deg: float
    longitude_deg: float
    elevation_m: float
    dc_capacity_kwp: float
    ac_capacity_kw: float
    surface_tilt_deg: float
    surface_azimuth_deg: float = 180.0
    gamma_pdc_per_c: float = -0.004
    inverter_efficiency_nominal: float = 0.96
    inverter_efficiency_reference: float = 0.9637
    albedo: float = 0.2
    dc_system_loss_fraction: float = 0.14
    transposition_model: str = "haydavies"
    temperature_model: str = "sapm"
    noct_c: float = 49.0
    module_efficiency: float = 0.19
    transmittance_absorptance: float = 0.9
    array_height: int = 1
    mount_standoff_inches: float = 4.0
    sapm_temperature_a: float = -3.47
    sapm_temperature_b: float = -0.0594
    sapm_delta_t_c: float = 3.0

    def __post_init__(self) -> None:
        numeric_fields = (
            "latitude_deg", "longitude_deg", "elevation_m", "dc_capacity_kwp",
            "ac_capacity_kw", "surface_tilt_deg", "surface_azimuth_deg",
            "gamma_pdc_per_c", "inverter_efficiency_nominal",
            "inverter_efficiency_reference", "albedo", "dc_system_loss_fraction",
            "noct_c", "module_efficiency", "transmittance_absorptance",
            "mount_standoff_inches", "sapm_temperature_a", "sapm_temperature_b",
            "sapm_delta_t_c",
        )
        for field in numeric_fields:
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{field} must be numeric")
            if not math.isfinite(float(value)):
                raise ValueError(f"{field} must be finite")
        if not -90 <= self.latitude_deg <= 90:
            raise ValueError("latitude_deg must be in [-90, 90]")
        if not -180 <= self.longitude_deg <= 180:
            raise ValueError("longitude_deg must be in [-180, 180]")
        if self.dc_capacity_kwp <= 0 or self.ac_capacity_kw <= 0:
            raise ValueError("PV DC and AC capacities must be positive")
        if not 0 <= self.surface_tilt_deg <= 90:
            raise ValueError("surface_tilt_deg must be in [0, 90]")
        if not 0 <= self.surface_azimuth_deg <= 360:
            raise ValueError("surface_azimuth_deg must be in [0, 360]")
        if not -0.02 <= self.gamma_pdc_per_c <= 0.01:
            raise ValueError("gamma_pdc_per_c must be in [-0.02, 0.01]")
        if not 0.5 <= self.inverter_efficiency_nominal <= 1:
            raise ValueError("inverter_efficiency_nominal must be in [0.5, 1]")
        if not 0.5 <= self.inverter_efficiency_reference <= 1:
            raise ValueError("inverter_efficiency_reference must be in [0.5, 1]")
        if not 0 <= self.albedo <= 1:
            raise ValueError("albedo must be in [0, 1]")
        if not 0 <= self.dc_system_loss_fraction < 1:
            raise ValueError("dc_system_loss_fraction must be in [0, 1)")
        if not isinstance(self.transposition_model, str):
            raise TypeError("transposition_model must be a string")
        if self.transposition_model not in {"haydavies", "perez"}:
            raise ValueError("transposition_model must be 'haydavies' or 'perez'")
        if not isinstance(self.temperature_model, str):
            raise TypeError("temperature_model must be a string")
        if self.temperature_model not in {"sapm", "noct_sam"}:
            raise ValueError("temperature_model must be 'sapm' or 'noct_sam'")
        if self.noct_c <= 20 or self.noct_c > 100:
            raise ValueError("noct_c must be in (20, 100]")
        if not 0 < self.module_efficiency < 1:
            raise ValueError("module_efficiency must be in (0, 1)")
        if not 0 < self.transmittance_absorptance <= 1:
            raise ValueError("transmittance_absorptance must be in (0, 1]")
        if isinstance(self.array_height, bool) or not isinstance(self.array_height, int):
            raise TypeError("array_height must be an integer")
        if self.array_height not in {1, 2}:
            raise ValueError("array_height must be 1 or 2")
        if self.mount_standoff_inches < 0:
            raise ValueError("mount_standoff_inches must be non-negative")
        if self.sapm_delta_t_c < 0:
            raise ValueError("sapm_delta_t_c must be non-negative")


@dataclass(frozen=True)
class PVSimulation:
    """Hourly PV result and aggregate metrics."""

    hourly: pd.DataFrame
    annual_ac_energy_kwh: float
    annual_dc_energy_kwh: float
    specific_yield_kwh_per_kwp: float
    ac_capacity_factor: float
    clipped_hours: int
    pvlib_version: str


def _complete_array(values: tuple[float | None, ...], field: str) -> np.ndarray:
    missing = [index for index, value in enumerate(values) if value is None]
    if missing:
        raise ValueError(
            f"PV simulation requires complete {field}; found {len(missing)} null samples "
            f"(first indices: {missing[:10]})"
        )
    result = np.asarray(values, dtype=float)
    if not np.isfinite(result).all():
        raise ValueError(f"PV input {field} contains non-finite values")
    return result


def simulate_pv_pvwatts(tmy: PvgisTmy, spec: PVSystemSpec) -> PVSimulation:
    """Simulate a fixed-tilt PV system from a complete hourly PVGIS TMY.

    The PVGIS irradiance time offset is applied only to solar geometry. Weather
    labels and the canonical TMY simulation index remain unchanged. Hourly AC
    power is treated as the representative power for that one-hour interval.

    Screening assumptions: Hay-Davies transposition, SAPM open-rack
    glass/glass cell-temperature coefficients by default, PVWatts v5 DC and
    inverter models, no explicit AOI/spectral/horizon correction, and one
    aggregate DC-side loss fraction. The result is not a certified design.
    """
    if not isinstance(tmy, PvgisTmy):
        raise TypeError("tmy must be a parsed PvgisTmy instance")
    if not isinstance(spec, PVSystemSpec):
        raise TypeError("spec must be a PVSystemSpec instance")
    timestamps = pd.DatetimeIndex(tmy.tmy_timestamps_utc)
    if timestamps.empty:
        raise ValueError("PVGIS TMY contains no timestamps")
    if timestamps.tz is None or str(timestamps.tz) != "UTC":
        raise ValueError("canonical TMY timestamps must be UTC-aware")
    if len(timestamps) > 1 and not (timestamps[1:] - timestamps[:-1] == pd.Timedelta(hours=1)).all():
        raise ValueError("PV simulation requires contiguous hourly TMY intervals")

    ghi = _complete_array(tmy.ghi_w_m2, "GHI")
    dni = _complete_array(tmy.dni_w_m2, "DNI")
    dhi = _complete_array(tmy.dhi_w_m2, "DHI")
    temp_air = _complete_array(tmy.temperature_c, "dry-bulb temperature")
    wind_speed = _complete_array(tmy.wind_speed_m_s, "wind speed")
    if any(len(values) != len(timestamps) for values in (ghi, dni, dhi, temp_air, wind_speed)):
        raise ValueError("PVGIS weather series lengths do not match timestamps")
    if any(np.any(values < 0) for values in (ghi, dni, dhi, wind_speed)):
        raise ValueError("irradiance and wind speed inputs cannot be negative")

    irradiance_times = timestamps + pd.to_timedelta(
        tmy.irradiance_time_offset_seconds, unit="s"
    )
    solar_position = pvlib.solarposition.get_solarposition(
        time=irradiance_times,
        latitude=spec.latitude_deg,
        longitude=spec.longitude_deg,
        altitude=spec.elevation_m,
        method="nrel_numpy",
    )
    dni_extra = pvlib.irradiance.get_extra_radiation(irradiance_times)
    relative_airmass = pvlib.atmosphere.get_relative_airmass(
        solar_position["apparent_zenith"]
    ).fillna(0.0)
    poa = pvlib.irradiance.get_total_irradiance(
        surface_tilt=spec.surface_tilt_deg,
        surface_azimuth=spec.surface_azimuth_deg,
        solar_zenith=solar_position["apparent_zenith"],
        solar_azimuth=solar_position["azimuth"],
        dni=pd.Series(dni, index=irradiance_times),
        ghi=pd.Series(ghi, index=irradiance_times),
        dhi=pd.Series(dhi, index=irradiance_times),
        dni_extra=dni_extra,
        albedo=spec.albedo,
        model=spec.transposition_model,
        airmass=relative_airmass,
    )
    temp_air_series = pd.Series(temp_air, index=irradiance_times)
    wind_speed_series = pd.Series(wind_speed, index=irradiance_times)
    if spec.temperature_model == "sapm":
        cell_temperature = pvlib.temperature.sapm_cell(
            poa_global=poa["poa_global"],
            temp_air=temp_air_series,
            wind_speed=wind_speed_series,
            a=spec.sapm_temperature_a,
            b=spec.sapm_temperature_b,
            deltaT=spec.sapm_delta_t_c,
        )
    else:
        cell_temperature = pvlib.temperature.noct_sam(
            poa_global=poa["poa_global"],
            temp_air=temp_air_series,
            wind_speed=wind_speed_series,
            noct=spec.noct_c,
            module_efficiency=spec.module_efficiency,
            effective_irradiance=poa["poa_global"],
            transmittance_absorptance=spec.transmittance_absorptance,
            array_height=spec.array_height,
            mount_standoff=spec.mount_standoff_inches,
        )
    dc_capacity_w = spec.dc_capacity_kwp * 1000.0
    dc_before_losses = pvlib.pvsystem.pvwatts_dc(
        effective_irradiance=poa["poa_global"],
        temp_cell=cell_temperature,
        pdc0=dc_capacity_w,
        gamma_pdc=spec.gamma_pdc_per_c,
    )
    dc_power = dc_before_losses * (1.0 - spec.dc_system_loss_fraction)

    ac_capacity_w = spec.ac_capacity_kw * 1000.0
    inverter_dc_limit_w = ac_capacity_w / spec.inverter_efficiency_nominal
    ac_power = pd.Series(0.0, index=irradiance_times, dtype=float)
    producing = dc_power > 0
    if producing.any():
        ac_power.loc[producing] = pvlib.inverter.pvwatts(
            pdc=dc_power.loc[producing],
            pdc0=inverter_dc_limit_w,
            eta_inv_nom=spec.inverter_efficiency_nominal,
            eta_inv_ref=spec.inverter_efficiency_reference,
        )
    ac_power = ac_power.clip(lower=0.0, upper=ac_capacity_w)
    clipped = ac_power >= ac_capacity_w - 1e-6
    hourly = pd.DataFrame(
        {
            "source_timestamp_utc": list(tmy.source_timestamps_utc),
            "irradiance_timestamp_utc": list(irradiance_times),
            "ghi_w_m2": ghi,
            "dni_w_m2": dni,
            "dhi_w_m2": dhi,
            "poa_global_w_m2": poa["poa_global"].to_numpy(dtype=float),
            "cell_temperature_c": cell_temperature.to_numpy(dtype=float),
            "dc_power_before_losses_w": dc_before_losses.to_numpy(dtype=float),
            "dc_power_w": dc_power.to_numpy(dtype=float),
            "ac_power_w": ac_power.to_numpy(dtype=float),
            "ac_energy_kwh": ac_power.to_numpy(dtype=float) / 1000.0,
            "clipped": clipped.to_numpy(dtype=bool),
        },
        index=timestamps,
    )
    hourly.index.name = "tmy_timestamp_utc"
    annual_ac = float(hourly["ac_energy_kwh"].sum())
    annual_dc = float(hourly["dc_power_w"].sum() / 1000.0)
    total_hours = float(len(hourly))
    return PVSimulation(
        hourly=hourly,
        annual_ac_energy_kwh=annual_ac,
        annual_dc_energy_kwh=annual_dc,
        specific_yield_kwh_per_kwp=annual_ac / spec.dc_capacity_kwp,
        ac_capacity_factor=annual_ac / (spec.ac_capacity_kw * total_hours),
        clipped_hours=int(clipped.sum()),
        pvlib_version=pvlib.__version__,
    )
