import pytest

from eso.optimization.tank_heater_sizing import (
    TankHeaterSizingSpec,
    size_tank_and_heaters,
)


def test_tank_and_heater_sizing_uses_explicit_water_properties_and_reserve():
    result = size_tank_and_heaters(
        TankHeaterSizingSpec(
            daily_heat_demand_kwh_th=8.0,
            usable_temperature_span_k=40.0,
            available_charge_hours=5.0,
            heater_efficiency=0.98,
            reserve_fraction=0.1,
            heater_count=2,
        )
    )
    assert result.required_usable_storage_kwh_th == pytest.approx(8.8)
    expected_kwh_per_litre = 1000 / 1000 * 4.186 / 3600 * 40
    assert result.required_tank_volume_litres == pytest.approx(8.8 / expected_kwh_per_litre)
    assert result.required_total_heater_power_kw_e == pytest.approx(8.8 / (5 * 0.98))
    assert result.required_power_per_heater_kw_e == pytest.approx(
        result.required_total_heater_power_kw_e / 2
    )


def test_sizing_flags_insufficient_existing_tank_and_heater_power_limit():
    result = size_tank_and_heaters(
        TankHeaterSizingSpec(
            daily_heat_demand_kwh_th=10.0,
            usable_temperature_span_k=30.0,
            available_charge_hours=3.0,
            heater_efficiency=0.95,
            installed_tank_volume_litres=100.0,
            maximum_total_heater_power_kw=2.0,
        )
    )
    assert result.tank_volume_sufficient is False
    assert result.heater_power_limit_satisfied is False
    assert result.actual_charge_hours_at_power_limit > 3.0


def test_sizing_rejects_nonphysical_inputs():
    with pytest.raises(ValueError, match="positive integer"):
        size_tank_and_heaters(
            TankHeaterSizingSpec(5, 30, 4, 0.95, heater_count=0)
        )


def test_catalog_candidate_enumeration_returns_feasible_pareto_frontier():
    from eso.optimization.tank_heater_sizing import enumerate_tank_heater_designs

    spec = TankHeaterSizingSpec(
        daily_heat_demand_kwh_th=8.0,
        usable_temperature_span_k=40.0,
        available_charge_hours=5.0,
        heater_efficiency=0.98,
    )
    candidates = enumerate_tank_heater_designs(
        spec,
        candidate_tank_volumes_litres=(300, 400, 500, 800),
        candidate_heater_ratings_kw_e=(1.0, 1.5, 2.0, 3.0),
        candidate_heater_counts=(1, 2),
    )
    assert candidates
    assert all(
        item.usable_storage_kwh_th >= spec.daily_heat_demand_kwh_th
        and item.total_heater_power_kw_e >= (
            spec.daily_heat_demand_kwh_th
            / (spec.available_charge_hours * spec.heater_efficiency)
        )
        for item in candidates
    )
    assert not any(
        other.tank_volume_litres <= item.tank_volume_litres
        and other.total_heater_power_kw_e <= item.total_heater_power_kw_e
        and (
            other.tank_volume_litres < item.tank_volume_litres
            or other.total_heater_power_kw_e < item.total_heater_power_kw_e
        )
        for item in candidates
        for other in candidates
    )
