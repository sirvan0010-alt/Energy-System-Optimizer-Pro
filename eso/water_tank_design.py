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
    """Solve 1-D heat flow through flat end layers with temperature-dependent k."""
    if area_m2 <= 0:
        raise ValueError("End-cap area must be > 0")
    delta_t = inside_temperature_c - ambient_temperature_c
    if delta_t <= 0:
        return 0.0, ambient_temperature_c

    def interfaces_for_heat_rate(heat_rate_w: float) -> tuple[float, ...]:
        interfaces = [inside_temperature_c]
        current_temperature = inside_temperature_c
        for layer in layers:
            if layer.thermal_conductivity_curve is None:
                conductivity = layer.thermal_conductivity_w_m_k
                next_temperature = (
                    current_temperature
                    - heat_rate_w * layer.thickness_m / (conductivity * area_m2)
                )
            else:
                curve = layer.thermal_conductivity_curve
                lower_temperature = max(
                    ambient_temperature_c, curve.minimum_temperature_c
                )
                if not lower_temperature < current_temperature <= curve.maximum_temperature_c:
                    raise ValueError(
                        f"Temperature range of end insulation layer '{layer.name}' "
                        "does not cover its operating range"
                    )

                def predicted_heat_rate(
                    outer_temperature_c: float,
                    *,
                    inner_temperature_c: float = current_temperature,
                    layer_spec: CylindricalInsulationLayer = layer,
                    end_area_m2: float = area_m2,
                ) -> float:
                    mean_temperature = 0.5 * (
                        inner_temperature_c + outer_temperature_c
                    )
                    conductivity = layer_spec.conductivity_at_temperature_c(
                        mean_temperature
                    )
                    return (
                        conductivity * end_area_m2
                        * (inner_temperature_c - outer_temperature_c)
                        / layer_spec.thickness_m
                    )

                if heat_rate_w > predicted_heat_rate(lower_temperature):
                    raise ValueError(
                        f"Heat flow exceeds conductivity-curve range for end layer "
                        f"'{layer.name}'"
                    )
                low_temperature = lower_temperature
                high_temperature = current_temperature
                for _ in range(80):
                    midpoint = 0.5 * (low_temperature + high_temperature)
                    if predicted_heat_rate(midpoint) > heat_rate_w:
                        low_temperature = midpoint
                    else:
                        high_temperature = midpoint
                next_temperature = 0.5 * (
                    low_temperature + high_temperature
                )
            if next_temperature < ambient_temperature_c:
                raise ValueError("End insulation heat flow drives a layer below ambient")
            interfaces.append(next_temperature)
            current_temperature = next_temperature
        return tuple(interfaces)

    def residual(heat_rate_w: float) -> float:
        interfaces = interfaces_for_heat_rate(heat_rate_w)
        convective_rate = (
            outside_h_w_m2_k * area_m2
            * (interfaces[-1] - ambient_temperature_c)
        )
        return heat_rate_w - convective_rate

    low_heat_rate = 0.0
    high_heat_rate = outside_h_w_m2_k * area_m2 * delta_t
    # Find the largest trial rate supported by all temperature-dependent layers.
    feasible_high = 0.0
    for _ in range(80):
        midpoint = 0.5 * (feasible_high + high_heat_rate)
        try:
            interfaces_for_heat_rate(midpoint)
            feasible_high = midpoint
        except ValueError:
            high_heat_rate = midpoint
    if feasible_high <= 0:
        raise ValueError("End insulation conductivity data do not cover the operating range")
    if residual(feasible_high) < 0:
        raise ValueError("End insulation cannot resolve the coupled heat-loss boundary")
    high_heat_rate = feasible_high
    for _ in range(100):
        midpoint = 0.5 * (low_heat_rate + high_heat_rate)
        if residual(midpoint) <= 0:
            low_heat_rate = midpoint
        else:
            high_heat_rate = midpoint
    heat_loss = 0.5 * (low_heat_rate + high_heat_rate)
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
    # End insulation covers the outside footprint of the insulated shell.
    end_area = pi * outer_radius**2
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



def create_stratified_water_tank_spec_from_insulation(
    design: WaterTankInsulationDesign,
    *,
    node_count: int,
    initial_node_temperatures_c: tuple[float, ...],
    minimum_temperature_c: float,
    maximum_temperature_c: float,
    inter_node_conductance_w_k: float = 0.0,
    water_density_kg_m3: float = 1000.0,
    specific_heat_kj_kg_k: float = 4.186,
):
    """Build a stratified tank spec using geometry-derived node UA values.

    The side-wall UA is distributed equally across equal-volume nodes. Top
    and bottom end-cap UA are assigned to the uppermost and lowest node.
    This maps steady insulation geometry into the transient multi-node model.
    """
    from .water_tank_stratified import StratifiedWaterTankSpec

    if node_count < 2:
        raise ValueError("node_count must be >= 2")
    if len(initial_node_temperatures_c) != node_count:
        raise ValueError("Initial temperature count must equal node_count")
    losses = calculate_water_tank_insulation_loss(design)
    delta_t = design.water_temperature_c - design.ambient_temperature_c
    side_ua = losses.side_heat_loss_w / delta_t
    top_ua = losses.top_heat_loss_w / delta_t
    bottom_ua = losses.bottom_heat_loss_w / delta_t
    node_ua = [side_ua / node_count] * node_count
    node_ua[0] += bottom_ua
    node_ua[-1] += top_ua
    return StratifiedWaterTankSpec(
        volume_litres=design.volume_litres,
        node_count=node_count,
        minimum_temperature_c=minimum_temperature_c,
        maximum_temperature_c=maximum_temperature_c,
        initial_node_temperatures_c=initial_node_temperatures_c,
        water_density_kg_m3=water_density_kg_m3,
        specific_heat_kj_kg_k=specific_heat_kj_kg_k,
        node_ambient_ua_w_k=tuple(node_ua),
        inter_node_conductance_w_k=inter_node_conductance_w_k,
    )
