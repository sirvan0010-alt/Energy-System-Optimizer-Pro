"""Steady radial heat loss through multilayer cylindrical insulation."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log

from .sand_properties import (
    SandBedEffectiveConductivityCurve,
    SandThermalConductivityCurve,
)
from .sand_thermal_conductivity import (
    packed_bed_effective_conductivity_at_temperature,
    packed_bed_effective_conductivity_with_radiation_at_temperature,
)


@dataclass(frozen=True)
class CylindricalInsulationLayer:
    name: str
    thickness_m: float
    thermal_conductivity_w_m_k: float | None = None
    thermal_conductivity_curve: SandThermalConductivityCurve | None = None

    def validate(self) -> None:
        if not self.name.strip():
            raise ValueError("layer name must not be empty")
        if not isfinite(self.thickness_m) or self.thickness_m <= 0:
            raise ValueError("layer thickness must be finite and > 0")
        has_constant = self.thermal_conductivity_w_m_k is not None
        has_curve = self.thermal_conductivity_curve is not None
        if has_constant == has_curve:
            raise ValueError(
                "provide exactly one of constant conductivity or conductivity_curve"
            )
        if has_constant and (
            not isfinite(self.thermal_conductivity_w_m_k)
            or self.thermal_conductivity_w_m_k <= 0
        ):
            raise ValueError("layer conductivity must be finite and > 0")

    def conductivity_at_temperature_c(self, temperature_c: float) -> float:
        if self.thermal_conductivity_curve is not None:
            return self.thermal_conductivity_curve.thermal_conductivity_w_m_k(
                temperature_c
            )
        return self.thermal_conductivity_w_m_k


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

    Layers may use a constant conductivity or a source-traceable conductivity
    curve. Variable-conductivity layers are solved iteratively using their
    mean layer temperature. The outer boundary uses convection only.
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

    radii = [inner_radius_m]
    for layer in layers:
        radii.append(radii[-1] + layer.thickness_m)
    outside_area = 2.0 * 3.141592653589793 * radii[-1] * cylinder_length_m
    convection_resistance = 1.0 / (
        outside_convection_coefficient_w_m2_k * outside_area
    )

    def interface_temperatures_for_heat_rate(
        heat_rate_w: float,
    ) -> tuple[tuple[float, ...], tuple[float, ...]]:
        temperatures = [inner_surface_temperature_c]
        resistances: list[float] = []
        current_temperature = inner_surface_temperature_c
        for index, layer in enumerate(layers):
            radius_in = radii[index]
            radius_out = radii[index + 1]
            logarithmic_ratio = log(radius_out / radius_in)
            if layer.thermal_conductivity_curve is not None and not (
                layer.thermal_conductivity_curve.minimum_temperature_c
                <= current_temperature
                <= layer.thermal_conductivity_curve.maximum_temperature_c
            ):
                raise ValueError(
                    f"Temperature range of insulation layer '{layer.name}' "
                    "does not cover its inner-surface temperature"
                )
            if heat_rate_w == 0:
                next_temperature = current_temperature
                resistance = 0.0
            elif layer.thermal_conductivity_curve is None:
                resistance = logarithmic_ratio / (
                    2.0 * 3.141592653589793
                    * cylinder_length_m
                    * layer.thermal_conductivity_w_m_k
                )
                next_temperature = current_temperature - heat_rate_w * resistance
            else:
                lower_temperature = max(
                    ambient_temperature_c,
                    layer.thermal_conductivity_curve.minimum_temperature_c,
                )
                if lower_temperature >= current_temperature:
                    raise ValueError(
                        f"Temperature range of insulation layer '{layer.name}' "
                        "does not cover the required operating range"
                    )

                def layer_heat_rate(
                    outer_temperature_c: float,
                    *,
                    inner_temperature_c: float = current_temperature,
                    layer_spec: CylindricalInsulationLayer = layer,
                    log_radius_ratio: float = logarithmic_ratio,
                ) -> float:
                    mean_temperature_c = 0.5 * (
                        inner_temperature_c + outer_temperature_c
                    )
                    conductivity = layer_spec.conductivity_at_temperature_c(
                        mean_temperature_c
                    )
                    return (
                        2.0 * 3.141592653589793 * cylinder_length_m
                        * conductivity
                        * (inner_temperature_c - outer_temperature_c)
                        / log_radius_ratio
                    )

                maximum_layer_heat_rate = layer_heat_rate(lower_temperature)
                if heat_rate_w > maximum_layer_heat_rate:
                    raise ValueError(
                        f"Heat flow exceeds conductivity-curve range for layer "
                        f"'{layer.name}'"
                    )
                low_temperature = lower_temperature
                high_temperature = current_temperature
                for _ in range(80):
                    midpoint = 0.5 * (low_temperature + high_temperature)
                    if layer_heat_rate(midpoint) > heat_rate_w:
                        low_temperature = midpoint
                    else:
                        high_temperature = midpoint
                next_temperature = 0.5 * (
                    low_temperature + high_temperature
                )
                resistance = (
                    current_temperature - next_temperature
                ) / heat_rate_w
            if next_temperature < ambient_temperature_c:
                raise ValueError(
                    f"Heat flow drives layer '{layer.name}' below ambient"
                )
            temperatures.append(next_temperature)
            resistances.append(resistance)
            current_temperature = next_temperature
        return tuple(temperatures), tuple(resistances)

    has_variable_layer = any(
        layer.thermal_conductivity_curve is not None for layer in layers
    )
    if not has_variable_layer:
        layer_resistances = []
        for index, layer in enumerate(layers):
            layer_resistances.append(
                log(radii[index + 1] / radii[index]) / (
                    2.0 * 3.141592653589793
                    * cylinder_length_m
                    * layer.thermal_conductivity_w_m_k
                )
            )
        total_resistance = sum(layer_resistances) + convection_resistance
        heat_loss = (
            inner_surface_temperature_c - ambient_temperature_c
        ) / total_resistance
        interface_temperatures, _ = interface_temperatures_for_heat_rate(
            heat_loss
        )
        outside_surface_temperature = interface_temperatures[-1]
    else:
        maximum_possible_heat_rate = (
            outside_convection_coefficient_w_m2_k
            * outside_area
            * (inner_surface_temperature_c - ambient_temperature_c)
        )

        def residual(heat_rate_w: float) -> float:
            temperatures, _ = interface_temperatures_for_heat_rate(heat_rate_w)
            outside_surface = temperatures[-1]
            convective_heat_rate = (
                outside_convection_coefficient_w_m2_k
                * outside_area
                * (outside_surface - ambient_temperature_c)
            )
            return heat_rate_w - convective_heat_rate

        low_heat_rate = 0.0
        high_heat_rate = maximum_possible_heat_rate
        # Find the maximum heat rate still inside every material curve range.
        feasible_heat_rate = 0.0
        infeasible_heat_rate = high_heat_rate
        for _ in range(80):
            midpoint = 0.5 * (feasible_heat_rate + infeasible_heat_rate)
            try:
                interface_temperatures_for_heat_rate(midpoint)
                feasible_heat_rate = midpoint
            except ValueError:
                infeasible_heat_rate = midpoint
        high_heat_rate = feasible_heat_rate
        if high_heat_rate <= 0 or residual(high_heat_rate) < 0:
            raise ValueError(
                "Insulation conductivity curves do not cover the coupled "
                "operating temperature range"
            )
        for _ in range(100):
            midpoint = 0.5 * (low_heat_rate + high_heat_rate)
            if residual(midpoint) <= 0:
                low_heat_rate = midpoint
            else:
                high_heat_rate = midpoint
        heat_loss = 0.5 * (low_heat_rate + high_heat_rate)
        interface_temperatures, layer_resistances = (
            interface_temperatures_for_heat_rate(heat_loss)
        )
        outside_surface_temperature = interface_temperatures[-1]
        total_resistance = (
            inner_surface_temperature_c - ambient_temperature_c
        ) / heat_loss

    convection_heat_loss = (
        outside_convection_coefficient_w_m2_k
        * outside_area
        * (outside_surface_temperature - ambient_temperature_c)
    )
    residual_w = heat_loss - convection_heat_loss
    if not has_variable_layer:
        total_resistance = sum(layer_resistances) + convection_resistance

    return CylindricalHeatLossResult(
        heat_loss_w=heat_loss,
        total_thermal_resistance_k_w=total_resistance,
        layer_resistances_k_w=tuple(layer_resistances),
        outside_convection_resistance_k_w=convection_resistance,
        interface_temperatures_c=interface_temperatures,
        outside_surface_temperature_c=outside_surface_temperature,
        energy_balance_residual_w=residual_w,
    )


@dataclass(frozen=True)
class SandBedCylindricalHeatLossResult:
    heat_loss_w: float
    bed_mean_temperature_c: float
    bed_outer_temperature_c: float
    effective_bed_conductivity_w_m_k: float
    insulation_result: CylindricalHeatLossResult
    bed_energy_balance_residual_w: float


def calculate_sand_bed_cylindrical_heat_loss(
    inner_radius_m: float,
    bed_outer_radius_m: float,
    cylinder_length_m: float,
    core_temperature_c: float,
    ambient_temperature_c: float,
    particle_conductivity_curve: SandThermalConductivityCurve,
    void_fraction: float,
    insulation_layers: tuple[CylindricalInsulationLayer, ...],
    outside_convection_coefficient_w_m2_k: float,
    *,
    air_pressure_pa: float = 101325.0,
    zbs_shape_factor: float = 1.25,
    radiation_gap_length_m: float | None = None,
    grain_emissivity: float | None = None,
    radiation_view_factor: float = 1.0,
    effective_bed_conductivity_curve: SandBedEffectiveConductivityCurve | None = None,
) -> SandBedCylindricalHeatLossResult:
    """Couple temperature-dependent ZBS bed conduction to multilayer insulation.

    The packed bed is treated as one radial cylindrical conduction layer,
    followed by constant-conductivity insulation layers and outside convection.
    This is a steady radial screening model; it does not resolve axial/end losses,
    transient wall storage, thermal bridges, or radial temperature fields.
    """
    if not isfinite(inner_radius_m) or inner_radius_m <= 0:
        raise ValueError("inner_radius_m must be finite and > 0")
    if not isfinite(bed_outer_radius_m) or bed_outer_radius_m <= inner_radius_m:
        raise ValueError("bed_outer_radius_m must be greater than inner_radius_m")
    if not isfinite(cylinder_length_m) or cylinder_length_m <= 0:
        raise ValueError("cylinder_length_m must be finite and > 0")
    if not isfinite(core_temperature_c) or not isfinite(ambient_temperature_c):
        raise ValueError("temperatures must be finite")
    if core_temperature_c <= ambient_temperature_c:
        raise ValueError("core temperature must be above ambient")
    if not insulation_layers:
        raise ValueError("At least one insulation layer is required")
    if (radiation_gap_length_m is None) != (grain_emissivity is None):
        raise ValueError(
            "radiation_gap_length_m and grain_emissivity must be provided together"
        )
    if (particle_conductivity_curve is None) == (
        effective_bed_conductivity_curve is None
    ):
        raise ValueError(
            "Provide exactly one of particle_conductivity_curve or "
            "effective_bed_conductivity_curve"
        )
    if effective_bed_conductivity_curve is not None and radiation_gap_length_m is not None:
        raise ValueError(
            "Do not add a separate radiation-gap term to measured effective bed conductivity"
        )

    bed_curve = (
        particle_conductivity_curve
        if particle_conductivity_curve is not None
        else effective_bed_conductivity_curve
    )
    lower_bed_temperature_c = max(
        ambient_temperature_c,
        bed_curve.minimum_temperature_c,
    )
    if lower_bed_temperature_c >= core_temperature_c:
        raise ValueError(
            "Particle conductivity curve does not cover a usable bed temperature range"
        )
    log_radius_ratio = log(bed_outer_radius_m / inner_radius_m)

    def bed_conductivity(mean_temperature_c: float) -> float:
        if effective_bed_conductivity_curve is not None:
            return effective_bed_conductivity_curve.thermal_conductivity_w_m_k(
                mean_temperature_c
            )
        if particle_conductivity_curve is None:
            raise ValueError("Particle conductivity curve is required for ZBS calculation")
        if radiation_gap_length_m is not None and grain_emissivity is not None:
            result = packed_bed_effective_conductivity_with_radiation_at_temperature(
                particle_conductivity_curve,
                mean_temperature_c,
                void_fraction,
                radiation_gap_length_m=radiation_gap_length_m,
                grain_emissivity=grain_emissivity,
                radiation_view_factor=radiation_view_factor,
                pressure_pa=air_pressure_pa,
                shape_factor=zbs_shape_factor,
            )
        else:
            result = packed_bed_effective_conductivity_at_temperature(
                particle_conductivity_curve,
                mean_temperature_c,
                void_fraction,
                pressure_pa=air_pressure_pa,
                shape_factor=zbs_shape_factor,
            )
        return result.effective_conductivity_w_m_k

    def bed_heat_rate(outer_temperature_c: float) -> float:
        mean_temperature_c = 0.5 * (core_temperature_c + outer_temperature_c)
        conductivity = bed_conductivity(mean_temperature_c)
        return (
            2.0 * 3.141592653589793 * cylinder_length_m
            * conductivity
            * (core_temperature_c - outer_temperature_c)
            / log_radius_ratio
        )

    maximum_bed_heat_rate = bed_heat_rate(lower_bed_temperature_c)
    if maximum_bed_heat_rate <= 0:
        raise ValueError("Packed-bed radial conduction limit is not positive")

    def bed_outer_temperature_for_heat_rate(heat_rate_w: float) -> float:
        if heat_rate_w <= 0:
            return core_temperature_c
        low = lower_bed_temperature_c
        high = core_temperature_c
        for _ in range(100):
            midpoint = 0.5 * (low + high)
            if bed_heat_rate(midpoint) > heat_rate_w:
                low = midpoint
            else:
                high = midpoint
        return 0.5 * (low + high)

    def system_residual(heat_rate_w: float) -> tuple[float, float, CylindricalHeatLossResult]:
        bed_outer_temperature = bed_outer_temperature_for_heat_rate(heat_rate_w)
        insulation = calculate_multilayer_cylindrical_heat_loss(
            inner_radius_m=bed_outer_radius_m,
            cylinder_length_m=cylinder_length_m,
            inner_surface_temperature_c=bed_outer_temperature,
            ambient_temperature_c=ambient_temperature_c,
            layers=insulation_layers,
            outside_convection_coefficient_w_m2_k=(
                outside_convection_coefficient_w_m2_k
            ),
        )
        return insulation.heat_loss_w - heat_rate_w, bed_outer_temperature, insulation

    lower = 0.0
    upper = maximum_bed_heat_rate
    lower_residual, _, _ = system_residual(lower)
    upper_residual, _, _ = system_residual(upper)
    if lower_residual < 0 or upper_residual > 0:
        raise ValueError(
            "No coupled radial heat-loss solution inside the supplied "
            "particle conductivity temperature range"
        )
    for _ in range(100):
        midpoint = 0.5 * (lower + upper)
        residual, _, _ = system_residual(midpoint)
        if residual > 0:
            lower = midpoint
        else:
            upper = midpoint
    heat_loss = 0.5 * (lower + upper)
    _, bed_outer_temperature, insulation_result = system_residual(heat_loss)
    bed_mean_temperature = 0.5 * (core_temperature_c + bed_outer_temperature)
    effective_conductivity = bed_conductivity(bed_mean_temperature)
    bed_heat_rate_final = bed_heat_rate(bed_outer_temperature)

    return SandBedCylindricalHeatLossResult(
        heat_loss_w=heat_loss,
        bed_mean_temperature_c=bed_mean_temperature,
        bed_outer_temperature_c=bed_outer_temperature,
        effective_bed_conductivity_w_m_k=effective_conductivity,
        insulation_result=insulation_result,
        bed_energy_balance_residual_w=bed_heat_rate_final - heat_loss,
    )
