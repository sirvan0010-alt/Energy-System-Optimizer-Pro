import pytest

from eso.energy_balance import EnergyBalanceLedger


def test_energy_ledger_closes_charge_case():
    ledger = EnergyBalanceLedger(
        heater_electricity_kwh_e=10.0,
        auxiliary_electricity_kwh_e=0.5,
        stored_energy_change_kwh_th=9.0,
        wall_and_standing_losses_kwh_th=1.5,
    )
    ledger.assert_closed()
    assert ledger.residual_kwh == pytest.approx(0.0)


def test_energy_ledger_closes_discharge_case_with_negative_storage_change():
    ledger = EnergyBalanceLedger(
        auxiliary_electricity_kwh_e=0.2,
        stored_energy_change_kwh_th=-8.0,
        useful_heat_delivered_kwh_th=7.7,
        wall_and_standing_losses_kwh_th=0.5,
    )
    ledger.assert_closed()
    assert ledger.residual_kwh == pytest.approx(0.0)


def test_energy_ledger_does_not_accept_negative_losses():
    with pytest.raises(ValueError):
        EnergyBalanceLedger(wall_and_standing_losses_kwh_th=-1.0).validate()
