import pytest

from eso.pv_electrical import (
    PVInverterMPPTSpec,
    PVModuleElectricalSpec,
    check_pv_string_compatibility,
)


def _module():
    return PVModuleElectricalSpec(
        model="Example 450 W module",
        rated_power_w=450,
        voc_stc_v=49.5,
        vmp_stc_v=41.5,
        isc_stc_a=11.5,
        imp_stc_a=10.85,
        voc_temperature_coefficient_per_c=-0.0028,
        vmp_temperature_coefficient_per_c=-0.0032,
        source_reference="test datasheet fixture",
    )


def _inverter():
    return PVInverterMPPTSpec(
        model="Example inverter",
        maximum_dc_voltage_v=1000,
        mppt_min_voltage_v=200,
        mppt_max_voltage_v=850,
        maximum_operating_current_a_per_mppt=30,
        maximum_short_circuit_current_a_per_mppt=40,
        maximum_parallel_strings_per_mppt=2,
        source_reference="test inverter datasheet fixture",
    )


def test_valid_pv_string_passes_cold_hot_voltage_and_current_checks():
    result = check_pv_string_compatibility(
        _module(), _inverter(),
        modules_per_string=16,
        parallel_strings_per_mppt=2,
        minimum_cell_temperature_c=-20,
        maximum_cell_temperature_c=75,
    )
    assert result.compatible
    assert result.voltage_ok
    assert result.current_ok
    assert result.string_count_ok
    assert result.dc_nameplate_kwp == pytest.approx(14.4)
    assert result.cold_string_voc_v > 16 * 49.5
    assert result.hot_string_vmp_v < 16 * 41.5


def test_pv_string_reports_cold_voc_and_hot_mppt_violations():
    inverter = PVInverterMPPTSpec(
        model="Low voltage inverter",
        maximum_dc_voltage_v=700,
        mppt_min_voltage_v=650,
        mppt_max_voltage_v=690,
        maximum_operating_current_a_per_mppt=30,
        maximum_short_circuit_current_a_per_mppt=40,
        maximum_parallel_strings_per_mppt=2,
        source_reference="test fixture",
    )
    result = check_pv_string_compatibility(
        _module(), inverter,
        modules_per_string=16,
        parallel_strings_per_mppt=1,
        minimum_cell_temperature_c=-25,
        maximum_cell_temperature_c=75,
    )
    assert not result.compatible
    assert not result.voltage_ok
    assert any("Voc" in issue for issue in result.violations)
    assert any("MPPT minimum" in issue for issue in result.violations)


def test_pv_string_checks_operating_and_short_circuit_current_and_string_count():
    inverter = PVInverterMPPTSpec(
        model="Low current inverter",
        maximum_dc_voltage_v=1000,
        mppt_min_voltage_v=200,
        mppt_max_voltage_v=850,
        maximum_operating_current_a_per_mppt=15,
        maximum_short_circuit_current_a_per_mppt=20,
        maximum_parallel_strings_per_mppt=1,
        source_reference="test fixture",
    )
    result = check_pv_string_compatibility(
        _module(), inverter,
        modules_per_string=16,
        parallel_strings_per_mppt=2,
        minimum_cell_temperature_c=-20,
        maximum_cell_temperature_c=75,
    )
    assert not result.compatible
    assert not result.current_ok
    assert not result.string_count_ok


def test_pv_string_rejects_non_integer_counts_and_invalid_temperatures():
    with pytest.raises(ValueError, match="integers"):
        check_pv_string_compatibility(
            _module(), _inverter(),
            modules_per_string=16.5,
            parallel_strings_per_mppt=1,
            minimum_cell_temperature_c=-20,
            maximum_cell_temperature_c=75,
        )
    with pytest.raises(ValueError, match="minimum < maximum"):
        check_pv_string_compatibility(
            _module(), _inverter(),
            modules_per_string=16,
            parallel_strings_per_mppt=1,
            minimum_cell_temperature_c=75,
            maximum_cell_temperature_c=75,
        )
