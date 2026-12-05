"""Steady radial heat loss through multilayer cylindrical insulation."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log


@dataclass(frozen=True)
class CylindricalInsulationLayer:
    name: str
    thickness_m: float
    thermal_conductivity_w_m_k: float

    def validate(self) -> None:
        if not self.name.strip():
            raise ValueError("layer name must not be empty")
        if not isfinite(self.thickness_m) or self.thickness_m <= 0:
            raise ValueError("layer thickness must be finite and > 0")
        if (
            not isfinite(self.thermal_conductivity_w_m_k)
            or self.thermal_conductivity_w_m_k <= 0
        ):
            raise ValueError("layer conductivity must be finite and > 0")


@dataclass(frozen=True)
class CylindricalHeatLossResult:
    heat_loss_w: float
    total_thermal_resistance_k_w: float
    layer_resistances_k_w: tuple[float, ...]
    outside_convection_resistance_k_w: float
    interface_temperatures_c: tuple[float, ...]
    outside_surface_temperature_c: float
    energy_balance_residual_w: float


def calculate_multilayer_cylindrical_heat_loss(
    inner_radius_m: float,
    cylinder_length_m: float,
    inner_surface_temperature_c: float,
    ambient_temperature_c: float,
    layers: tuple[CylindricalInsulationLayer, ...],
    outside_convection_coefficient_w_m2_k: float,
) -> CylindricalHeatLossResult:
    """Calculate steady radial heat loss through cylindrical layers.

    The inner-surface temperature is prescribed. Each layer has constant,
    isotropic conductivity. The outer boundary uses convection only.
    End-cap losses, thermal bridges, contact resistance, radiation and
    transient heat capacity are not represented.
    """
    values = (
        inner_radius_m,
        cylinder_length_m,
        inner_surface_temperature_c,
        ambient_temperature_c,
        outside_convection_coefficient_w_m2_k,
    )
    if any(not isfinite(value) for value in values):
        raise ValueError("cylindrical heat-loss inputs must be finite")
    if inner_radius_m <= 0 or cylinder_length_m <= 0:
        raise ValueError("inner radius and cylinder length must be > 0")
    if outside_convection_coefficient_w_m2_k <= 0:
        raise ValueError("outside convection coefficient must be > 0")
    if not layers:
        raise ValueError("At least one insulation layer is required")
    if inner_surface_temperature_c < ambient_temperature_c:
        raise ValueError("inner surface must not be colder than ambient")
    for layer in layers:
        layer.validate()

    radius = inner_radius_m
    layer_resistances: list[float] = []
    for layer in layers:
        outer_radius = radius + layer.thickness_m
        resistance = log(outer_radius / radius) / (
            2.0 * 3.141592653589793
            * cylinder_length_m
            * layer.thermal_conductivity_w_m_k
        )
        layer_resistances.append(resistance)
        radius = outer_radius

    outside_area = 2.0 * 3.141592653589793 * radius * cylinder_length_m
    convection_resistance = 1.0 / (
        outside_convection_coefficient_w_m2_k * outside_area
    )
    total_resistance = sum(layer_resistances) + convection_resistance
    heat_loss = (
        inner_surface_temperature_c - ambient_temperature_c
    ) / total_resistance

    interface_temperatures = [inner_surface_temperature_c]
    temperature = inner_surface_temperature_c
    for resistance in layer_resistances:
        temperature -= heat_loss * resistance
        interface_temperatures.append(temperature)
    outside_surface_temperature = temperature
    convection_heat_loss = (
        outside_convection_coefficient_w_m2_k
        * outside_area
        * (outside_surface_temperature_c - ambient_temperature_c)
    )
    residual = heat_loss - convection_heat_loss

    return CylindricalHeatLossResult(
        heat_loss_w=heat_loss,
        total_thermal_resistance_k_w=total_resistance,
        layer_resistances_k_w=tuple(layer_resistances),
        outside_convection_resistance_k_w=convection_resistance,
        interface_temperatures_c=tuple(interface_temperatures),
        outside_surface_temperature_c=outside_surface_temperature,
        energy_balance_residual_w=residual,
    )
