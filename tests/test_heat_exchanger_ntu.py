import pytest

from eso.heat_exchanger import calculate_lmtd_heat_exchanger
from eso.heat_exchanger_ntu import calculate_ntu_heat_exchanger


@pytest.mark.parametrize("arrangement", ["counterflow", "parallel"])
def test_ntu_matches_independent_lmtd_solution(arrangement):
    args = {
        "hot_inlet_temperature_c": 500.0,
        "cold_inlet_temperature_c": 100.0,
        "hot_mass_flow_kg_s": 1.2,
        "cold_mass_flow_kg_s": 0.9,
        "hot_specific_heat_j_kg_k": 1010.0,
        "cold_specific_heat_j_kg_k": 4180.0,
        "ua_w_k": 750.0,
        "flow_arrangement": arrangement,
    }
    lmtd = calculate_lmtd_heat_exchanger(**args)
    ntu = calculate_ntu_heat_exchanger(**args)
    assert ntu.heat_transfer_w == pytest.approx(lmtd.heat_transfer_w, rel=2e-7)
    assert ntu.hot_outlet_temperature_c == pytest.approx(lmtd.hot_outlet_temperature_c, abs=1e-7)
    assert ntu.cold_outlet_temperature_c == pytest.approx(lmtd.cold_outlet_temperature_c, abs=1e-7)
    assert ntu.hot_side_energy_residual_w == pytest.approx(0.0, abs=1e-7)
    assert ntu.cold_side_energy_residual_w == pytest.approx(0.0, abs=1e-7)


def test_ntu_respects_minimum_approach_and_maximum_duty():
    args = {
        "hot_inlet_temperature_c": 400.0,
        "cold_inlet_temperature_c": 100.0,
        "hot_mass_flow_kg_s": 1.0,
        "cold_mass_flow_kg_s": 1.0,
        "hot_specific_heat_j_kg_k": 1000.0,
        "cold_specific_heat_j_kg_k": 1000.0,
        "ua_w_k": 5000.0,
        "minimum_approach_k": 40.0,
    }
    result = calculate_ntu_heat_exchanger(**args)
    assert result.minimum_approach_k >= 40.0 - 1e-7
    capped = calculate_ntu_heat_exchanger(**args, maximum_heat_transfer_w=20_000.0)
    assert capped.heat_transfer_w <= 20_000.0 + 1e-8


def test_ntu_rejects_invalid_inputs_and_zero_duty_limit():
    with pytest.raises(ValueError):
        calculate_ntu_heat_exchanger(400, 100, 0, 1, 1000, 1000, 500)
    result = calculate_ntu_heat_exchanger(
        400, 100, 1, 1, 1000, 1000, 500,
        maximum_heat_transfer_w=0,
    )
    assert result.heat_transfer_w == 0
