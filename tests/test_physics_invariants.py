"""Independent physical invariants for the technology screening models.

These tests check conservation laws and analytical limits independently of
the implementation's own residual calculations. Test fixtures use explicit
reference conditions; they are not manufacturer validation datasets.
"""
from __future__ import annotations

from math import exp, pi

import pytest

from eso.storage import BatterySpec, simulate_battery
from eso.thermal import HeatPumpSpec, heat_pump_production
from eso.water_tank_stratified import (
    StratifiedWaterTankSpec,
    simulate_stratified_water_tank,
)
from eso.wind import WindTurbineSpec


@pytest.mark.parametrize(
    ("outdoor_temperature_c", "requested_heat_kwh_th", "timestep_hours"),
    [
        (-10.0, 2.0, 1.0),
        (-5.0, 8.0, 0.5),
        (0.0, 12.0, 2.0),
        (7.5, 1.0, 1.0),
        (10.0, 100.0, 1.0),
    ],
)
def test_heat_pump_first_law_and_rated_capacity(
    outdoor_temperature_c: float,
    requested_heat_kwh_th: float,
    timestep_hours: float,
) -> None:
    spec = HeatPumpSpec(
        rated_capacity_kw_th=8.0,
        cop_points_cop=((-10.0, 2.0), (0.0, 3.0), (10.0, 4.0)),
    )
    result = heat_pump_production(
        spec, requested_heat_kwh_th, timestep_hours, outdoor_temperature_c
    )

    assert result.useful_heat_kwh_th == pytest.approx(
        result.electric_input_kwh_e + result.ambient_heat_kwh_th,
        abs=1e-12,
    )
    assert result.cop is not None and result.cop >= 1.0
    assert result.useful_heat_kwh_th <= spec.rated_capacity_kw_th * timestep_hours + 1e-12
    if result.useful_heat_kwh_th > 0:
        assert result.useful_heat_kwh_th / result.electric_input_kwh_e == pytest.approx(
            result.cop
        )


def test_wind_manufacturer_curve_does_not_exceed_betz_limit_for_declared_rotor() -> None:
    # Standard test-air density is explicit here; this is a fixture check,
    # not a substitute for density-correcting a real manufacturer's curve.
    air_density_kg_m3 = 1.225
    rotor_diameter_m = 8.0
    swept_area_m2 = pi * (rotor_diameter_m / 2.0) ** 2
    betz_factor = 16.0 / 27.0
    curve = (
        (0.0, 0.0),
        (3.0, 0.0),
        (5.0, 1.0),
        (8.0, 5.0),
        (12.0, 10.0),
        (20.0, 10.0),
        (25.0, 0.0),
    )
    spec = WindTurbineSpec(
        rated_power_kw=10.0,
        hub_height_m=30.0,
        power_curve_kw=curve,
        cut_in_speed_m_s=3.0,
        rated_speed_m_s=12.0,
        cut_out_speed_m_s=25.0,
        rotor_diameter_m=rotor_diameter_m,
    )
    spec.validate()

    for wind_speed_m_s, electrical_power_kw in curve:
        available_wind_power_kw = (
            0.5 * air_density_kg_m3 * swept_area_m2 * wind_speed_m_s**3 / 1000.0
        )
        maximum_extractable_kw = betz_factor * available_wind_power_kw
        assert electrical_power_kw <= maximum_extractable_kw + 1e-12


def test_battery_soc_energy_transition_matches_independent_state_reconstruction() -> None:
    spec = BatterySpec(
        capacity_kwh=12.0,
        max_charge_kw=4.0,
        max_discharge_kw=3.0,
        charge_efficiency=0.93,
        discharge_efficiency=0.91,
        min_soc=0.10,
        max_soc=0.90,
        initial_soc=0.50,
    )
    result = simulate_battery(
        pv_kwh=(6.0, 0.0, 2.0, 0.0, 5.0),
        load_kwh=(1.0, 3.0, 4.0, 1.0, 1.0),
        spec=spec,
        timestep_hours=1.0,
    )

    previous_stored_kwh = spec.capacity_kwh * spec.initial_soc
    for row in result.hours:
        reconstructed_change_kwh = (
            row.charge_kwh * spec.charge_efficiency
            - row.discharge_kwh / spec.discharge_efficiency
        )
        stored_from_soc_kwh = row.soc * spec.capacity_kwh
        assert stored_from_soc_kwh - previous_stored_kwh == pytest.approx(
            reconstructed_change_kwh, abs=1e-10
        )
        assert spec.min_soc - 1e-12 <= row.soc <= spec.max_soc + 1e-12
        previous_stored_kwh = stored_from_soc_kwh


def test_uniform_water_tank_cooling_converges_to_analytic_exponential_solution() -> None:
    initial_temperature_c = 60.0
    ambient_temperature_c = 20.0
    ua_w_k = 3.0
    node_mass_kg = 100.0
    water_cp_kj_kg_k = 4.186
    total_time_hours = 1.0

    spec = StratifiedWaterTankSpec(
        volume_litres=300.0,
        node_count=3,
        minimum_temperature_c=0.0,
        maximum_temperature_c=90.0,
        initial_node_temperatures_c=(initial_temperature_c,) * 3,
        water_density_kg_m3=1000.0,
        specific_heat_kj_kg_k=water_cp_kj_kg_k,
        node_ambient_ua_w_k=(ua_w_k,) * 3,
        inter_node_conductance_w_k=0.0,
    )
    exact_temperature_c = ambient_temperature_c + (
        initial_temperature_c - ambient_temperature_c
    ) * exp(
        -ua_w_k * total_time_hours * 3600.0
        / (node_mass_kg * water_cp_kj_kg_k * 1000.0)
    )

    errors = []
    for steps in (1, 2, 4, 8, 16):
        dt_hours = total_time_hours / steps
        zeros = tuple((0.0, 0.0, 0.0) for _ in range(steps))
        result = simulate_stratified_water_tank(
            charge_power_kw_th=zeros,
            discharge_power_kw_th=zeros,
            spec=spec,
            ambient_temperature_c=ambient_temperature_c,
            timestep_hours=dt_hours,
        )
        assert result.max_abs_balance_residual_kwh_th < 1e-10
        for temperature_c in result.final_node_temperatures_c:
            assert temperature_c == pytest.approx(
                result.final_node_temperatures_c[0], abs=1e-12
            )
        errors.append(abs(result.final_node_temperatures_c[0] - exact_temperature_c))

    assert errors[1] < errors[0]
    assert errors[2] < errors[1]
    assert errors[3] < errors[2]
    assert errors[4] < errors[3]
    assert errors[-1] < 0.001
