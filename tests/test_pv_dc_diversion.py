import numpy as np
import pytest

from eso.pv_dc_diversion import PVDCBranchSpec, allocate_pv_dc_link_power


def _spec():
    return PVDCBranchSpec(
        heater_converter_efficiency=0.95,
        heater_max_input_power_kw=2.0,
        heater_max_input_current_a=10.0,
        heater_min_input_voltage_v=100.0,
        heater_max_input_voltage_v=400.0,
        inverter_efficiency=0.97,
        inverter_max_dc_input_power_kw=5.0,
        source_reference="explicit test fixture",
    )


def test_8760h_dc_allocation_never_double_counts_heater_and_inverter_power():
    n = 8760
    dc = np.where(np.arange(n) % 24 < 12, 4.0, 0.0)
    voltage = np.full(n, 350.0)
    request = np.full(n, 1.5)
    result = allocate_pv_dc_link_power(dc, voltage, request, _spec())

    assert result.heater_dc_input_kw.shape == (n,)
    assert np.all(result.heater_dc_input_kw <= 2.0 + 1e-9)
    assert np.all(result.heater_dc_input_kw <= voltage * 10.0 / 1000.0 + 1e-9)
    assert np.allclose(result.heater_terminal_power_kw, result.heater_dc_input_kw * 0.95)
    assert np.allclose(
        result.heater_dc_input_kw
        + result.inverter_dc_input_kw
        + result.curtailed_dc_power_kw,
        dc,
        atol=1e-9,
    )
    assert np.allclose(result.inverter_ac_output_kw, result.inverter_dc_input_kw * 0.97)
    assert np.max(np.abs(result.dc_balance_residual_kw)) < 1e-9


def test_dc_allocation_applies_current_limit_before_inverter_allocation():
    result = allocate_pv_dc_link_power([5.0], [100.0], [2.0], _spec())
    assert result.heater_dc_input_kw[0] == pytest.approx(1.0)
    assert result.heater_terminal_power_kw[0] == pytest.approx(0.95)
    assert result.inverter_dc_input_kw[0] == pytest.approx(4.0)


def test_dc_allocation_rejects_mismatched_or_nonphysical_profiles():
    with pytest.raises(ValueError, match="equal lengths"):
        allocate_pv_dc_link_power([1.0], [300.0, 300.0], [1.0], _spec())
    with pytest.raises(ValueError, match="voltage"):
        allocate_pv_dc_link_power([1.0], [0.0], [1.0], _spec())


def test_dc_allocation_disables_heater_branch_above_converter_maximum_voltage():
    result = allocate_pv_dc_link_power([4.0], [450.0], [2.0], _spec())
    assert result.heater_dc_input_kw[0] == pytest.approx(0.0)
    assert result.inverter_dc_input_kw[0] == pytest.approx(4.0)
    assert result.heater_terminal_power_kw[0] == pytest.approx(0.0)


def test_dc_allocation_disables_heater_branch_below_converter_minimum_voltage():
    result = allocate_pv_dc_link_power([4.0], [80.0], [2.0], _spec())
    assert result.heater_dc_input_kw[0] == pytest.approx(0.0)
    assert result.inverter_dc_input_kw[0] == pytest.approx(4.0)
