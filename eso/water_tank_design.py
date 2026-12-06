"""Geometric and thermal-loss design checks for vertical cylindrical hot-water tanks.

The module deliberately consumes source-traceable insulation properties. It does
not ship invented manufacturer conductivity values. Side-wall losses reuse the
multilayer cylindrical resistance solver; top and bottom are treated as flat
layers with outside convection.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite, pi, sqrt

from .thermal_insulation import (
    CylindricalInsulationLayer,
    calculate_multilayer_cylindrical_heat_loss,
)


@dataclass(frozen=True)
class WaterTankInsulationDesign:
    volume_litres: float
    height_m: float
    water_temperature_c: float
    ambient_temperature_c: float
    side_layers: tuple[CylindricalInsulationLayer, ...]
    end_layers: tuple[CylindricalInsulationLayer, ...]
    outside_convection_coefficient_w_m2_k: float = 8.0

    def validate(self) -> None:
        numeric = (
            self.volume_litres, self.height_m, self.water_temperature_c,
            self.ambient_temperature_c,
            self.outside_convection_coefficient_w_m2_k,
        )
        if any(not isfinite(x) for x in numeric):
            raise ValueError("Tank design inputs must be finite")
        if self.volume_litres <= 0 or self.height_m <= 0:
            raise ValueError("Tank volume and height must be > 0")
        if self.water_temperature_c <= self.ambient_temperature_c:
            raise ValueError("Water temperature must exceed ambient temperature")
        if self.outside_convection_coefficient_w_m2_k <= 0:
            raise ValueError("Outside convection coefficient must be > 0")
        if not self.side_layers or not self.end_layers:
            raise ValueError("Side and end insulation layers are both required")
        for layer in self.side_layers + self.end_layers:
            layer.validate()


@dataclass(frozen=True)
class WaterTankInsulationResult:
    inner_diameter_m: float
    inner_height_m: float
    outer_diameter_m: float
    side_heat_loss_w: float
    top_heat_loss_w: float
    bottom_heat_loss_w: float
    total_heat_loss_w: float
    standing_loss_coefficient_w_k: float
    side_outer_surface_temperature_c: float
    top_outer_surface_temperature_c: float
    bottom_outer_surface_temperature_c: float
    total_insulation_thickness_m: float


def _flat_end_loss(
    area_m2: float,
    inside_temperature_c: float,
    ambient_temperature_c: float,
    layers: tuple[CylindricalInsulationLayer, ...],
    outside_h_w_m2_k: float,
) -> tuple[float, float]:
    resistance = 1.0 / (outside_h_w_m2_k * area_m2)
    for layer in layers:
        # A conductivity curve is evaluated at the mean temperature of the
        # layer; iteration below is required because the temperature is unknown.
        if layer.thermal_conductivity_curve is None:
            conductivity = layer.thermal_conductivity_w_m_k
        else:
            conductivity = layer.conductivity_at_temperature_c(
                0.5 * (inside_temperature_c + ambient_temperature_c)
            )
        resistance += layer.thickness_m / (conductivity * area_m2)
    heat_loss = (inside_temperature_c - ambient_temperature_c) / resistance
    surface_temperature = ambient_temperature_c + heat_loss / (
        outside_h_w_m2_k * area_m2
    )
    return heat_loss, surface_temperature


def calculate_water_tank_insulation_loss(
    design: WaterTankInsulationDesign,
) -> WaterTankInsulationResult:
    """Calculate steady standing loss for a vertical cylindrical tank.

    Includes cylindrical side wall, top and bottom conduction and external
    convection. Excludes tank shell, supports, pipework, fittings, thermal
    bridges, radiation, internal stratification and transient cooldown.
    """
    design.validate()
    volume_m3 = design.volume_litres / 1000.0
    inner_radius = sqrt(volume_m3 / (pi * design.height_m))
    diameter = 2.0 * inner_radius
    side = calculate_multilayer_cylindrical_heat_loss(
        inner_radius_m=inner_radius,
        cylinder_length_m=design.height_m,
        inner_surface_temperature_c=design.water_temperature_c,
        ambient_temperature_c=design.ambient_temperature_c,
        layers=design.side_layers,
        outside_convection_coefficient_w_m2_k=(
            design.outside_convection_coefficient_w_m2_k
        ),
    )
    outer_radius = inner_radius + sum(x.thickness_m for x in design.side_layers)
    end_area = pi * inner_radius**2
    top_loss, top_surface = _flat_end_loss(
        end_area, design.water_temperature_c, design.ambient_temperature_c,
        design.end_layers, design.outside_convection_coefficient_w_m2_k,
    )
    bottom_loss, bottom_surface = _flat_end_loss(
        end_area, design.water_temperature_c, design.ambient_temperature_c,
        design.end_layers, design.outside_convection_coefficient_w_m2_k,
    )
    total = side.heat_loss_w + top_loss + bottom_loss
    delta_t = design.water_temperature_c - design.ambient_temperature_c
    return WaterTankInsulationResult(
        inner_diameter_m=diameter,
        inner_height_m=design.height_m,
        outer_diameter_m=2.0 * outer_radius,
        side_heat_loss_w=side.heat_loss_w,
        top_heat_loss_w=top_loss,
        bottom_heat_loss_w=bottom_loss,
        total_heat_loss_w=total,
        standing_loss_coefficient_w_k=total / delta_t,
        side_outer_surface_temperature_c=side.outside_surface_temperature_c,
        top_outer_surface_temperature_c=top_surface,
        bottom_outer_surface_temperature_c=bottom_surface,
        total_insulation_thickness_m=sum(
            x.thickness_m for x in design.side_layers
        ),
    )


@dataclass(frozen=True)
class WaterTankCooldownResult:
    water_mass_kg: float
    thermal_time_constant_hours: float
    hours_to_minimum_temperature: float
    initial_temperature_c: float
    minimum_temperature_c: float
    ambient_temperature_c: float
    standing_loss_coefficient_w_k: float


def estimate_water_tank_cooldown(
    design: WaterTankInsulationDesign,
    *,
    initial_temperature_c: float,
    minimum_temperature_c: float,
    water_density_kg_m3: float = 1000.0,
    specific_heat_j_kg_k: float = 4186.0,
) -> WaterTankCooldownResult:
    """Estimate ideal well-mixed cooldown time using the calculated tank UA.

    Uses a single thermal capacitance and constant UA:
    T(t)-Tamb = (T0-Tamb)*exp(-UA*t/(m*cp)).
    UA is evaluated at the initial water temperature and held constant during\n    cooldown. This is a first-order estimate, not a stratified tank simulation.
    """
    from math import log

    design.validate()
    values = (
        initial_temperature_c, minimum_temperature_c,
        water_density_kg_m3, specific_heat_j_kg_k,
    )
    if any(not isfinite(x) for x in values):
        raise ValueError("Cooldown inputs must be finite")
    if water_density_kg_m3 <= 0 or specific_heat_j_kg_k <= 0:
        raise ValueError("Water density and heat capacity must be > 0")
    if initial_temperature_c <= design.ambient_temperature_c:
        raise ValueError("Initial temperature must exceed ambient")
    if minimum_temperature_c >= initial_temperature_c:
        raise ValueError("Minimum temperature must be below initial temperature")
    if minimum_temperature_c <= design.ambient_temperature_c:
        raise ValueError("Minimum temperature must exceed ambient")

    loss_design = replace(design, water_temperature_c=initial_temperature_c)
    losses = calculate_water_tank_insulation_loss(loss_design)
    mass = design.volume_litres / 1000.0 * water_density_kg_m3
    ua = losses.standing_loss_coefficient_w_k
    capacitance_j_k = mass * specific_heat_j_kg_k
    tau_seconds = capacitance_j_k / ua
    hours = tau_seconds / 3600.0 * log(
        (initial_temperature_c - design.ambient_temperature_c)
        / (minimum_temperature_c - design.ambient_temperature_c)
    )
    return WaterTankCooldownResult(
        water_mass_kg=mass,
        thermal_time_constant_hours=tau_seconds / 3600.0,
        hours_to_minimum_temperature=hours,
        initial_temperature_c=initial_temperature_c,
        minimum_temperature_c=minimum_temperature_c,
        ambient_temperature_c=design.ambient_temperature_c,
        standing_loss_coefficient_w_k=ua,
    )
