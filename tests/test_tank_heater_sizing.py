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
