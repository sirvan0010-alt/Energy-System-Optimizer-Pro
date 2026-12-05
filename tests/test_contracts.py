import pytest

from eso.contracts import MODEL_CONTRACT_SCHEMA_VERSION, energy_balance_residual_kwh


def test_model_contract_version_is_semver_like():
    assert MODEL_CONTRACT_SCHEMA_VERSION == "1.0.0"


def test_energy_balance_residual_accounts_for_storage_change_and_losses():
    # 10 kWh input = 2 kWh output + 7 kWh stored + 1 kWh losses.
    assert energy_balance_residual_kwh(10, 2, 7, 1) == pytest.approx(0)


def test_energy_balance_allows_negative_storage_change():
    # 1 kWh input + 4 kWh released from storage = 5 kWh output.
    assert energy_balance_residual_kwh(1, 5, -4, 0) == pytest.approx(0)


@pytest.mark.parametrize(
    "values",
    [
        (-1, 0, 0, 0),
        (0, -1, 0, 0),
        (0, 0, 0, -1),
        (float("nan"), 0, 0, 0),
        (0, 0, float("inf"), 0),
    ],
)
def test_energy_balance_rejects_invalid_values(values):
    with pytest.raises(ValueError):
        energy_balance_residual_kwh(*values)
