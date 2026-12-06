from math import pi, sqrt

import pytest

from eso.thermal_insulation import CylindricalInsulationLayer
from eso.water_tank_design import (
    WaterTankInsulationDesign,
    calculate_water_tank_insulation_loss,
    estimate_water_tank_cooldown,
)


def _design(thickness):
    side = (CylindricalInsulationLayer("mineral wool", thickness, 0.04),)
    ends = (CylindricalInsulationLayer("mineral wool", thickness, 0.04),)
    return WaterTankInsulationDesign(
        volume_litres=1000,
        height_m=2.0,
        water_temperature_c=60.0,
        ambient_temperature_c=20.0,
        side_layers=side,
        end_layers=ends,
    )


def test_cylindrical_tank_loss_includes_side_top_and_bottom():
    result = calculate_water_tank_insulation_loss(_design(0.1))
    assert result.inner_diameter_m > 0
    assert result.outer_diameter_m > result.inner_diameter_m
    assert result.side_heat_loss_w > 0
    assert result.top_heat_loss_w > 0
    assert result.bottom_heat_loss_w > 0
    assert result.total_heat_loss_w == pytest.approx(
        result.side_heat_loss_w + result.top_heat_loss_w + result.bottom_heat_loss_w
    )
    assert result.standing_loss_coefficient_w_k == pytest.approx(
        result.total_heat_loss_w / 40.0
    )


def test_thicker_insulation_reduces_steady_standing_loss():
    thin = calculate_water_tank_insulation_loss(_design(0.05))
    thick = calculate_water_tank_insulation_loss(_design(0.15))
    assert thick.total_heat_loss_w < thin.total_heat_loss_w


def test_tank_insulation_rejects_missing_layers_and_invalid_temperature():
    with pytest.raises(ValueError, match="both required"):
        calculate_water_tank_insulation_loss(
            WaterTankInsulationDesign(
                500, 1.5, 60, 20,
                (CylindricalInsulationLayer("wool", 0.1, 0.04),), (),
            )
        )
    with pytest.raises(ValueError, match="exceed ambient"):
        calculate_water_tank_insulation_loss(
            WaterTankInsulationDesign(
                500, 1.5, 15, 20,
                (CylindricalInsulationLayer("wool", 0.1, 0.04),),
                (CylindricalInsulationLayer("wool", 0.1, 0.04),),
            )
        )


def test_thicker_insulation_increases_estimated_cooldown_time():
    thin = estimate_water_tank_cooldown(
        _design(0.05), initial_temperature_c=75, minimum_temperature_c=45
    )
    thick = estimate_water_tank_cooldown(
        _design(0.15), initial_temperature_c=75, minimum_temperature_c=45
    )
    assert thick.hours_to_minimum_temperature > thin.hours_to_minimum_temperature
    assert thick.thermal_time_constant_hours > thin.thermal_time_constant_hours


def test_end_cap_losses_use_outer_insulated_footprint():
    design = _design(0.1)
    result = calculate_water_tank_insulation_loss(design)
    inner_radius = sqrt(1.0 / (pi * 2.0))
    outer_radius = inner_radius + 0.1
    end_area = pi * outer_radius**2
    resistance = 0.1 / (0.04 * end_area) + 1.0 / (8.0 * end_area)
    expected_loss = 40.0 / resistance
    assert result.top_heat_loss_w == pytest.approx(expected_loss)
    assert result.bottom_heat_loss_w == pytest.approx(expected_loss)
