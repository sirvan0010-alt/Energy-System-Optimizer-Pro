from datetime import UTC

import numpy as np
import pandas as pd
import pytest

from eso.optimization.oemof_adapter import (
    DispatchInput,
    EVDepartureRequirement,
    EVOptimizationSpec,
    optimize_annual_dispatch,
)


def _ev_input(ev):
    n = 8760
    return DispatchInput(
        timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
        electric_demand_kw=np.full(n, 0.8),
        pv_available_kw=np.zeros(n),
        grid_import_limit_kw=3.0,
        grid_import_price_per_kwh=np.full(n, 0.25),
        ev=ev,
    )


def test_ev_spec_validates_connection_profile_and_departure_requirements():
    n = 8760
    availability = np.zeros(n)
    availability[100:104] = 1.0
    spec = EVOptimizationSpec(
        capacity_kwh=60.0,
        initial_soc=0.2,
        minimum_soc=0.1,
        maximum_soc=0.9,
        max_charge_kw=7.0,
        charge_efficiency=0.9,
        availability_fraction=availability,
        departure_requirements=(EVDepartureRequirement(103, 0.4),),
    )
    normalized = _ev_input(spec).normalized()
    assert normalized["ev"]["availability_fraction"].sum() == 4.0

    with pytest.raises(ValueError, match="availability_fraction must be <= 1"):
        _ev_input(
            EVOptimizationSpec(
                capacity_kwh=60.0,
                initial_soc=0.2,
                minimum_soc=0.1,
                maximum_soc=0.9,
                max_charge_kw=7.0,
                charge_efficiency=0.9,
                availability_fraction=np.full(n, 1.1),
            )
        ).normalized()

    with pytest.raises(ValueError, match="interval_index"):
        _ev_input(
            EVOptimizationSpec(
                capacity_kwh=60.0,
                initial_soc=0.2,
                minimum_soc=0.1,
                maximum_soc=0.9,
                max_charge_kw=7.0,
                charge_efficiency=0.9,
                availability_fraction=np.ones(n),
                departure_requirements=(EVDepartureRequirement(n, 0.4),),
            )
        ).normalized()


def test_ev_charges_only_when_connected_and_meets_departure_soc():
    n = 8760
    availability = np.zeros(n)
    availability[100:104] = 1.0
    pv = np.zeros(n)
    pv[100:104] = 3.1
    ev = EVOptimizationSpec(
        capacity_kwh=40.0,
        initial_soc=0.2,
        minimum_soc=0.1,
        maximum_soc=0.9,
        max_charge_kw=7.0,
        charge_efficiency=0.9,
        availability_fraction=availability,
        departure_requirements=(EVDepartureRequirement(103, 0.4),),
    )
    result = optimize_annual_dispatch(
        _ev_input(ev)._replace() if hasattr(_ev_input(ev), "_replace") else _ev_input(ev)
    ) if False else optimize_annual_dispatch(
        DispatchInput(
            timestamps=pd.date_range("2025-01-01", periods=n, freq="h", tz=UTC),
            electric_demand_kw=np.full(n, 0.8),
            pv_available_kw=pv,
            grid_import_limit_kw=3.0,
            grid_import_price_per_kwh=np.full(n, 0.25),
            ev=ev,
        )
    )

    assert result.ev_charge_kw is not None
    assert np.all(result.ev_charge_kw[~availability.astype(bool)] < 1e-8)
    assert np.all(result.ev_charge_kw <= 7.0 + 1e-7)
    assert result.ev_soc[103] >= 0.4 - 1e-7
    assert result.ev_soc[-1] >= result.ev_soc[103] - 1e-7
    assert result.max_electric_balance_residual_kw < 1e-7
