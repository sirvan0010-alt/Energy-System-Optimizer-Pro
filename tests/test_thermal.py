import pytest

from eso.thermal import (
    ElectricBoilerSpec,
    HeatPumpSpec,
    LpgBoilerSpec,
    electric_boiler_production,
    heat_pump_production,
    lpg_boiler_production,
)


def test_heat_pump_interpolates_cop_and_reports_clamping():
    spec = HeatPumpSpec(8, ((-10, 2.0), (0, 3.0), (10, 4.0)))
    result = heat_pump_production(spec, 6, 1, -5)
    assert result.useful_heat_kwh_th == pytest.approx(6)
    assert result.cop == pytest.approx(2.5)
    assert result.electric_input_kwh_e == pytest.approx(2.4)
    assert result.status == "OK"
    assert result.ambient_heat_kwh_th == pytest.approx(3.6)
    cold = heat_pump_production(spec, 6, 1, -20)
    assert cold.status == "CLAMPED"
    assert cold.cop == pytest.approx(2.0)


def test_electric_boiler_and_lpg_fuel_input():
    electric = electric_boiler_production(ElectricBoilerSpec(9, 0.98), 5, 1)
    assert electric.useful_heat_kwh_th == pytest.approx(5)
    assert electric.electric_input_kwh_e == pytest.approx(5 / 0.98)
    assert electric.conversion_loss_kwh == pytest.approx(5 / 0.98 - 5)
    lpg = lpg_boiler_production(LpgBoilerSpec(12, 0.9), 6, 1)
    assert lpg.useful_heat_kwh_th == pytest.approx(6)
    assert lpg.fuel_input_kwh_lhv == pytest.approx(6 / 0.9)
    assert lpg.conversion_loss_kwh == pytest.approx(6 / 0.9 - 6)


def test_component_models_reject_invalid_values():
    with pytest.raises(ValueError):
        HeatPumpSpec(8, ((0, 3), (0, 4))).validate()
    with pytest.raises(ValueError):
        ElectricBoilerSpec(0).validate()
    with pytest.raises(ValueError):
        LpgBoilerSpec(8, 1.1).validate()
