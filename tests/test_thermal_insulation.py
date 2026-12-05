import math

import pytest

from eso.thermal_insulation import (
    CylindricalInsulationLayer,
    calculate_multilayer_cylindrical_heat_loss,
)


def test_single_layer_cylinder_matches_analytic_radial_resistance():
    radius = 0.5
    length = 2.0
    thickness = 0.1
    conductivity = 0.04
    h = 10.0
    layer = CylindricalInsulationLayer("mineral wool", thickness, conductivity)
    result = calculate_multilayer_cylindrical_heat_loss(
        radius, length, 300.0, 20.0, (layer,), h
    )
    r_cond = math.log((radius + thickness) / radius) / (
        2 * math.pi * length * conductivity
    )
    r_conv = 1 / (h * 2 * math.pi * (radius + thickness) * length)
    expected = 280.0 / (r_cond + r_conv)
    assert result.heat_loss_w == pytest.approx(expected)
    assert result.energy_balance_residual_w == pytest.approx(0.0, abs=1e-10)


def test_multilayer_cylinder_adds_series_resistances_and_monotonic_temperatures():
    layers = (
        CylindricalInsulationLayer("hot-face board", 0.05, 0.12),
        CylindricalInsulationLayer("mineral wool", 0.20, 0.045),
        CylindricalInsulationLayer("outer jacket", 0.003, 15.0),
    )
    result = calculate_multilayer_cylindrical_heat_loss(
        0.4, 1.8, 450.0, 20.0, layers, 8.0
    )
    assert result.heat_loss_w > 0
    assert len(result.layer_resistances_k_w) == 3
    assert all(
        a > b for a, b in zip(
            result.interface_temperatures_c,
            result.interface_temperatures_c[1:],
        )
    )
    assert result.outside_surface_temperature_c > 20.0
    assert result.energy_balance_residual_w == pytest.approx(0.0, abs=1e-9)


def test_multilayer_cylinder_rejects_invalid_geometry_and_layers():
    with pytest.raises(ValueError):
        calculate_multilayer_cylindrical_heat_loss(
            0.0, 2.0, 300.0, 20.0,
            (CylindricalInsulationLayer("bad", 0.1, 0.04),), 10.0
        )
    with pytest.raises(ValueError):
        CylindricalInsulationLayer("bad", 0.0, 0.04).validate()
