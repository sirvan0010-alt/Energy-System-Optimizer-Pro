"""PV string and inverter MPPT compatibility checks from datasheet inputs.

This module performs deterministic electrical limit checks. It does not
replace a complete electrical design, grid-code review or installer approval.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class PVModuleElectricalSpec:
    model: str
    rated_power_w: float
    voc_stc_v: float
    vmp_stc_v: float
    isc_stc_a: float
    imp_stc_a: float
    voc_temperature_coefficient_per_c: float
    vmp_temperature_coefficient_per_c: float
    source_reference: str
    data_quality: str = "MANUFACTURER_DATASHEET"

    def validate(self) -> None:
        if not self.model.strip() or not self.source_reference.strip():
            raise ValueError("PV module model and source reference are required")
        for name in (
            "rated_power_w", "voc_stc_v", "vmp_stc_v",
            "isc_stc_a", "imp_stc_a",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        for name in (
            "voc_temperature_coefficient_per_c",
            "vmp_temperature_coefficient_per_c",
        ):
            value = getattr(self, name)
            if not isfinite(value) or not -0.02 <= value <= 0.01:
                raise ValueError(f"{name} must be finite and in [-0.02, 0.01]")
        if self.vmp_stc_v >= self.voc_stc_v:
            raise ValueError("Vmp must be below Voc")
        if self.imp_stc_a > self.isc_stc_a:
            raise ValueError("Imp must not exceed Isc")


@dataclass(frozen=True)
class PVInverterMPPTSpec:
    model: str
    maximum_dc_voltage_v: float
    mppt_min_voltage_v: float
    mppt_max_voltage_v: float
    maximum_operating_current_a_per_mppt: float
    maximum_short_circuit_current_a_per_mppt: float
    maximum_parallel_strings_per_mppt: int
    source_reference: str

    def validate(self) -> None:
        if not self.model.strip() or not self.source_reference.strip():
            raise ValueError("Inverter model and source reference are required")
        for name in (
            "maximum_dc_voltage_v", "mppt_min_voltage_v", "mppt_max_voltage_v",
            "maximum_operating_current_a_per_mppt",
            "maximum_short_circuit_current_a_per_mppt",
        ):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if not self.mppt_min_voltage_v < self.mppt_max_voltage_v:
            raise ValueError("MPPT minimum voltage must be below maximum")
        if self.mppt_max_voltage_v > self.maximum_dc_voltage_v:
            raise ValueError("MPPT maximum voltage cannot exceed maximum DC voltage")
        if (
            isinstance(self.maximum_parallel_strings_per_mppt, bool)
            or not isinstance(self.maximum_parallel_strings_per_mppt, int)
        ):
            raise ValueError("Maximum parallel strings per MPPT must be an integer")
        if self.maximum_parallel_strings_per_mppt < 1:
            raise ValueError("Maximum parallel strings per MPPT must be >= 1")


@dataclass(frozen=True)
class PVStringCheckResult:
    modules_per_string: int
    parallel_strings_per_mppt: int
    total_modules_on_mppt: int
    dc_nameplate_kwp: float
    cold_string_voc_v: float
    hot_string_vmp_v: float
    cold_string_vmp_v: float
    operating_current_a: float
    short_circuit_current_a: float
    voltage_ok: bool
    current_ok: bool
    string_count_ok: bool
    compatible: bool
    violations: tuple[str, ...]
    module_source: str
    inverter_source: str


def check_pv_string_compatibility(
    module: PVModuleElectricalSpec,
    inverter: PVInverterMPPTSpec,
    *,
    modules_per_string: int,
    parallel_strings_per_mppt: int,
    minimum_cell_temperature_c: float,
    maximum_cell_temperature_c: float,
) -> PVStringCheckResult:
    """Check cold Voc, hot/cold Vmp and MPPT input currents for one MPPT."""
    module.validate()
    inverter.validate()
    if (
        isinstance(modules_per_string, bool)
        or not isinstance(modules_per_string, int)
        or isinstance(parallel_strings_per_mppt, bool)
        or not isinstance(parallel_strings_per_mppt, int)
    ):
        raise ValueError("Module and parallel string counts must be integers")
    if modules_per_string < 1 or parallel_strings_per_mppt < 1:
        raise ValueError("Module and parallel string counts must be positive")
    if (
        not isfinite(minimum_cell_temperature_c)
        or not isfinite(maximum_cell_temperature_c)
        or minimum_cell_temperature_c >= maximum_cell_temperature_c
    ):
        raise ValueError("Cell temperatures must be finite and minimum < maximum")

    cold_factor_voc = 1.0 + module.voc_temperature_coefficient_per_c * (
        minimum_cell_temperature_c - 25.0
    )
    cold_factor_vmp = 1.0 + module.vmp_temperature_coefficient_per_c * (
        minimum_cell_temperature_c - 25.0
    )
    hot_factor_vmp = 1.0 + module.vmp_temperature_coefficient_per_c * (
        maximum_cell_temperature_c - 25.0
    )
    if min(cold_factor_voc, cold_factor_vmp, hot_factor_vmp) <= 0:
        raise ValueError("Temperature coefficients produce non-physical module voltage")

    cold_voc = modules_per_string * module.voc_stc_v * cold_factor_voc
    cold_vmp = modules_per_string * module.vmp_stc_v * cold_factor_vmp
    hot_vmp = modules_per_string * module.vmp_stc_v * hot_factor_vmp
    operating_current = parallel_strings_per_mppt * module.imp_stc_a
    short_circuit_current = parallel_strings_per_mppt * module.isc_stc_a

    violations = []
    if cold_voc > inverter.maximum_dc_voltage_v:
        violations.append("Cold-corrected string Voc exceeds inverter maximum DC voltage")
    if hot_vmp < inverter.mppt_min_voltage_v:
        violations.append("Hot-corrected string Vmp is below MPPT minimum voltage")
    if cold_vmp > inverter.mppt_max_voltage_v:
        violations.append("Cold-corrected string Vmp exceeds MPPT maximum voltage")
    voltage_ok = not any(
        item.startswith(("Cold-corrected string Voc", "Hot-corrected", "Cold-corrected string Vmp"))
        for item in violations
    )

    if operating_current > inverter.maximum_operating_current_a_per_mppt:
        violations.append("Parallel-string operating current exceeds MPPT limit")
    if short_circuit_current > inverter.maximum_short_circuit_current_a_per_mppt:
        violations.append("Parallel-string short-circuit current exceeds MPPT limit")
    current_ok = not any("current exceeds" in item for item in violations)

    string_count_ok = (
        parallel_strings_per_mppt <= inverter.maximum_parallel_strings_per_mppt
    )
    if not string_count_ok:
        violations.append("Parallel string count exceeds inverter MPPT limit")

    return PVStringCheckResult(
        modules_per_string=modules_per_string,
        parallel_strings_per_mppt=parallel_strings_per_mppt,
        total_modules_on_mppt=modules_per_string * parallel_strings_per_mppt,
        dc_nameplate_kwp=(
            modules_per_string * parallel_strings_per_mppt * module.rated_power_w / 1000.0
        ),
        cold_string_voc_v=cold_voc,
        hot_string_vmp_v=hot_vmp,
        cold_string_vmp_v=cold_vmp,
        operating_current_a=operating_current,
        short_circuit_current_a=short_circuit_current,
        voltage_ok=voltage_ok,
        current_ok=current_ok,
        string_count_ok=string_count_ok,
        compatible=voltage_ok and current_ok and string_count_ok,
        violations=tuple(violations),
        module_source=module.source_reference,
        inverter_source=inverter.source_reference,
    )
