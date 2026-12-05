import pytest

from eso.heat_exchanger import calculate_lmtd_heat_exchanger


def test_counterflow_lmtd_heat_exchanger_closes_both_side_energy_balances():
    result = calculate_lmtd_heat_exchanger(
        hot_inlet_temperature_c=500.0,
        cold_inlet_temperature_c=100.0,
        hot_mass_flow_kg_s=1.0,
        cold_mass_flow_kg_s=1.0,
        hot_specific_heat_j_kg_k=1000.0,
        cold_specific_heat_j_kg_k=1000.0,
        ua_w_k=500.0,
        flow_arrangement="counterflow",
        minimum_approach_k=10.0,
    )
    assert result.heat_transfer_w > 0
    assert result.hot_outlet_temperature_c < 500.0
    assert result.cold_outlet_temperature_c > 100.0
    assert result.minimum_approach_k >= 10.0 - 1e-8
    assert result.hot_side_energy_residual_w == pytest.approx(0.0, abs=1e-8)
    assert result.cold_side_energy_residual_w == pytest.approx(0.0, abs=1e-8)


def test_parallel_and_counterflow_are_not_assumed_equivalent():
    args = {
        "hot_inlet_temperature_c": 400.0,
        "cold_inlet_temperature_c": 50.0,
        "hot_mass_flow_kg_s": 1.0,
        "cold_mass_flow_kg_s": 1.0,
        "hot_specific_heat_j_kg_k": 1000.0,
        "cold_specific_heat_j_kg_k": 1000.0,
        "ua_w_k": 800.0,
    }
    counter = calculate_lmtd_heat_exchanger(**args, flow_arrangement="counterflow")
    parallel = calculate_lmtd_heat_exchanger(**args, flow_arrangement="parallel")
    assert counter.heat_transfer_w > parallel.heat_transfer_w


def test_minimum_approach_limits_heat_transfer():
    result = calculate_lmtd_heat_exchanger(
        400.0, 100.0, 1.0, 1.0, 1000.0, 1000.0, 5000.0,
        minimum_approach_k=50.0,
    )
    assert result.minimum_approach_k >= 50.0 - 1e-7
    assert result.heat_transfer_w > 0


def test_maximum_heat_transfer_cap_is_respected():
    result = calculate_lmtd_heat_exchanger(
        400.0, 100.0, 1.0, 1.0, 1000.0, 1000.0, 5000.0,
        maximum_heat_transfer_w=25_000.0,
    )
    assert result.heat_transfer_w <= 25_000.0 + 1e-8
    assert result.limiting_reason == "maximum_heat_transfer_limit"


def test_invalid_flow_and_temperature_crossing_are_handled():
    with pytest.raises(ValueError):
        calculate_lmtd_heat_exchanger(400, 100, 0, 1, 1000, 1000, 500)
    result = calculate_lmtd_heat_exchanger(
        100, 120, 1, 1, 1000, 1000, 500
    )
    assert result.heat_transfer_w == 0.0



def test_zero_maximum_heat_transfer_limit_returns_zero_duty():
    result = calculate_lmtd_heat_exchanger(
        400.0, 100.0, 1.0, 1.0, 1000.0, 1000.0, 500.0,
        maximum_heat_transfer_w=0.0,
    )
    assert result.heat_transfer_w == 0.0
    assert result.limiting_reason == "maximum_heat_transfer_limit"
