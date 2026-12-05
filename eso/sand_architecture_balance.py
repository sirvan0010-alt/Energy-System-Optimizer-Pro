"""Independent system-boundary balances for sand-battery architectures.

The adapters recompute storage change from final solid enthalpy and compare it
with the independently reported heater/fluid input, useful output, losses and
auxiliary consumption. External thermal input for an embedded coil is the heat
crossing the coil-fluid boundary; upstream source efficiency is not inferred.
"""
from __future__ import annotations

from math import isfinite

from .energy_balance import EnergyBalanceLedger
from .air_properties import air_specific_enthalpy_j_kg
from .sand_battery import SandBedSpec
from .sand_heating import (
    HeatedAirSandSimulation,
    ProtectedDirectHeaterSimulation,
    TubeSandSimulation,
)
from .sand_air_plant import SandAirPlantSimulation


def _bed_storage_kwh(bed: SandBedSpec, temperatures_c: tuple[float, ...]) -> float:
    node_mass = bed.sand_mass_kg / bed.node_count
    if len(temperatures_c) != bed.node_count:
        raise ValueError("Temperature profile does not match bed node_count")
    if bed.heat_capacity_curve is not None:
        reference = bed.heat_capacity_curve.specific_enthalpy_kj_kg(
            bed.ambient_temperature_c
        )
        return sum(
            node_mass * (
                bed.heat_capacity_curve.specific_enthalpy_kj_kg(value) - reference
            ) / 3600.0
            for value in temperatures_c
        )
    return sum(
        node_mass * bed.specific_heat_kj_kg_k
        * (value - bed.ambient_temperature_c) / 3600.0
        for value in temperatures_c
    )


def _storage_change(bed: SandBedSpec, final_profile: tuple[float, ...]) -> float:
    initial = (bed.initial_temperature_c,) * bed.node_count
    return _bed_storage_kwh(bed, final_profile) - _bed_storage_kwh(bed, initial)


def balance_protected_direct_heater(
    result: ProtectedDirectHeaterSimulation,
    bed: SandBedSpec,
) -> EnergyBalanceLedger:
    """Close direct-heater electricity against conversion, storage and losses."""
    conversion_loss = (
        result.total_electrical_energy_kwh - result.total_heat_to_sand_kwh_th
    )
    if conversion_loss < -1e-8:
        raise ValueError("Direct-heater output exceeds electrical input")
    return EnergyBalanceLedger(
        heater_electricity_kwh_e=result.total_electrical_energy_kwh,
        stored_energy_change_kwh_th=_storage_change(
            bed, result.final_sand_temperatures_c
        ),
        wall_and_standing_losses_kwh_th=result.total_wall_loss_kwh_th,
        heater_conversion_losses_kwh_th=max(0.0, conversion_loss),
    )


def balance_electric_hot_air_heater(
    result: HeatedAirSandSimulation,
    bed: SandBedSpec,
    *,
    timestep_hours: float,
) -> EnergyBalanceLedger:
    """Close heater electricity, fan electricity, air exhaust and bed storage."""
    if not isfinite(timestep_hours) or timestep_hours <= 0:
        raise ValueError("timestep_hours must be finite and > 0")
    heater_heat = sum(
        step.delivered_heat_kw_th * timestep_hours
        for step in result.heater_steps
    )
    air_to_bed = result.bed.total_air_heat_to_solid_kwh_th
    if air_to_bed < -1e-8:
        raise ValueError(
            "This adapter is for hot-air charging; use the plant-discharge ledger "
            "for heat recovery from a hot bed."
        )
    if len(result.air_mass_flow_kg_s) != len(result.heater_steps):
        raise ValueError("Retained air mass-flow series does not match heater intervals")
    baseline_air_input = 0.0
    for flow, heater_step in zip(result.air_mass_flow_kg_s, result.heater_steps):
        inlet_k = heater_step.inlet_air_temperature_c + 273.15
        ambient_k = bed.ambient_temperature_c + 273.15
        if bed.use_temperature_dependent_air_properties:
            delta_h = (
                air_specific_enthalpy_j_kg(
                    inlet_k, allow_low_temperature_extension=True
                )
                - air_specific_enthalpy_j_kg(
                    ambient_k, allow_low_temperature_extension=True
                )
            )
        else:
            delta_h = (
                bed.air_specific_heat_j_kg_k
                * (heater_step.inlet_air_temperature_c - bed.ambient_temperature_c)
            )
        baseline_air_input += flow * delta_h * timestep_hours / 3_600_000.0
    if baseline_air_input < -1e-8:
        raise ValueError("Hot-air charging adapter requires inlet air >= ambient")
    conversion_loss = result.total_heater_electricity_kwh - heater_heat
    exhaust = baseline_air_input + heater_heat - air_to_bed
    if conversion_loss < -1e-8 or exhaust < -1e-8:
        raise ValueError("Hot-air energy terms are inconsistent")
    return EnergyBalanceLedger(
        heater_electricity_kwh_e=result.total_heater_electricity_kwh,
        auxiliary_electricity_kwh_e=result.total_auxiliary_fan_electricity_kwh,
        external_thermal_input_kwh_th=max(0.0, baseline_air_input),
        stored_energy_change_kwh_th=_storage_change(
            bed, result.bed.final_solid_temperatures_c
        ),
        wall_and_standing_losses_kwh_th=result.bed.total_wall_loss_kwh_th,
        heater_conversion_losses_kwh_th=max(0.0, conversion_loss),
        exhaust_or_vapor_enthalpy_kwh_th=max(0.0, exhaust),
        auxiliary_energy_dissipation_kwh=result.total_auxiliary_fan_electricity_kwh,
    )


def balance_embedded_tube(
    result: TubeSandSimulation,
    bed: SandBedSpec,
) -> EnergyBalanceLedger:
    """Close heat crossing the coil boundary; upstream thermal-source energy is external."""
    transferred = result.total_heat_to_sand_kwh_th
    return EnergyBalanceLedger(
        auxiliary_electricity_kwh_e=result.total_auxiliary_electricity_kwh,
        external_thermal_input_kwh_th=max(0.0, transferred),
        stored_energy_change_kwh_th=_storage_change(
            bed, result.final_sand_temperatures_c
        ),
        useful_heat_delivered_kwh_th=max(0.0, -transferred),
        wall_and_standing_losses_kwh_th=sum(
            step.wall_loss_kwh_th for step in result.steps
        ),
        auxiliary_energy_dissipation_kwh=result.total_auxiliary_electricity_kwh,
    )


def balance_sand_air_plant_discharge(
    result: SandAirPlantSimulation,
    bed: SandBedSpec,
) -> EnergyBalanceLedger:
    """Close bed discharge into useful secondary heat plus residual hot-air exhaust."""
    if any(step.bed_to_air_heat_kwh_th < -1e-9 for step in result.steps):
        raise ValueError("Plant discharge ledger requires discharge-only intervals")
    bed_to_air = sum(step.bed_to_air_heat_kwh_th for step in result.steps)
    useful = result.total_useful_heat_delivered_kwh_th
    if useful > bed_to_air + 1e-7:
        raise ValueError("Useful heat exceeds heat extracted from the bed")
    return EnergyBalanceLedger(
        auxiliary_electricity_kwh_e=result.total_fan_electricity_kwh_e,
        stored_energy_change_kwh_th=_storage_change(
            bed, result.bed_simulation.final_solid_temperatures_c
        ),
        useful_heat_delivered_kwh_th=useful,
        wall_and_standing_losses_kwh_th=(
            result.bed_simulation.total_wall_loss_kwh_th
        ),
        exhaust_or_vapor_enthalpy_kwh_th=max(0.0, bed_to_air - useful),
        auxiliary_energy_dissipation_kwh=result.total_fan_electricity_kwh_e,
    )
