"""Traceable import of laboratory/literature material property curves."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from .sand_properties import (
    SandBedEffectiveConductivityCurve,
    SandHeatCapacityCurve,
    SandThermalConductivityCurve,
)

PROPERTY_UNITS = {
    "specific_heat_kj_kg_k": "kJ/(kg K)",
    "particle_conductivity_w_m_k": "W/(m K)",
    "packed_bed_effective_conductivity_w_m_k": "W/(m K)",
}
REQUIRED_COLUMNS = (
    "sample_id",
    "batch_id",
    "material_name",
    "material_grade",
    "property_name",
    "temperature_c",
    "value",
    "unit",
    "source_title",
    "source_reference",
    "measurement_method",
    "data_quality",
    "uncertainty_note",
)


@dataclass(frozen=True)
class SandMaterialPropertyCurve:
    sample_id: str
    batch_id: str
    material_name: str
    material_grade: str
    property_name: str
    points_c_value: tuple[tuple[float, float], ...]
    unit: str
    source_title: str
    source_reference: str
    measurement_method: str
    data_quality: str
    uncertainty_note: str

    def validate(self) -> None:
        if self.property_name not in PROPERTY_UNITS:
            raise ValueError(f"Unsupported material property: {self.property_name}")
        if self.unit != PROPERTY_UNITS[self.property_name]:
            raise ValueError(
                f"{self.property_name} requires unit {PROPERTY_UNITS[self.property_name]!r}"
            )
        for name in (
            "sample_id", "batch_id", "material_name", "material_grade",
            "source_title", "source_reference", "measurement_method",
            "uncertainty_note",
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty")
        if self.data_quality not in {
            "MEASURED_SOURCE",
            "GRAPH_DIGITIZED_APPROXIMATE",
            "ASSUMED_SCREENING",
        }:
            raise ValueError("Unsupported data_quality value")
        if len(self.points_c_value) < 2:
            raise ValueError("At least two temperature points are required")
        previous = None
        for temperature, value in self.points_c_value:
            if not isfinite(temperature) or not isfinite(value) or value <= 0:
                raise ValueError("Material curve points must be finite and positive")
            if previous is not None and temperature <= previous:
                raise ValueError("Material curve temperatures must strictly increase")
            previous = temperature

    def to_heat_capacity_curve(self) -> SandHeatCapacityCurve:
        self.validate()
        if self.property_name != "specific_heat_kj_kg_k":
            raise ValueError("Curve is not a specific-heat dataset")
        return SandHeatCapacityCurve(
            material_name=self.material_name,
            material_grade=self.material_grade,
            points_c_kj_kg_k=self.points_c_value,
            source_title=self.source_title,
            source_reference=self.source_reference,
            measurement_method=self.measurement_method,
            data_quality=self.data_quality,
            uncertainty_note=self.uncertainty_note,
        )

    def to_particle_conductivity_curve(self) -> SandThermalConductivityCurve:
        self.validate()
        if self.property_name != "particle_conductivity_w_m_k":
            raise ValueError("Curve is not an intrinsic particle-conductivity dataset")
        return SandThermalConductivityCurve(
            material_name=self.material_name,
            material_grade=self.material_grade,
            points_c_w_m_k=self.points_c_value,
            source_title=self.source_title,
            source_reference=self.source_reference,
            measurement_method=self.measurement_method,
            data_quality=self.data_quality,
            uncertainty_note=self.uncertainty_note,
        )

    def to_effective_bed_conductivity_curve(
        self,
    ) -> SandBedEffectiveConductivityCurve:
        self.validate()
        if self.property_name != "packed_bed_effective_conductivity_w_m_k":
            raise ValueError("Curve is not a packed-bed effective-conductivity dataset")
        return SandBedEffectiveConductivityCurve(
            material_name=self.material_name,
            material_grade=self.material_grade,
            points_c_w_m_k=self.points_c_value,
            source_title=self.source_title,
            source_reference=self.source_reference,
            measurement_method=self.measurement_method,
            data_quality=self.data_quality,
            uncertainty_note=self.uncertainty_note,
        )


def load_sand_material_property_curves(
    path: str | Path,
) -> tuple[SandMaterialPropertyCurve, ...]:
    """Load one or more sample/property curves; never extrapolates or fills data."""
    source = Path(path)
    grouped: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    with source.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = tuple(reader.fieldnames or ())
        missing = [name for name in REQUIRED_COLUMNS if name not in columns]
        if missing:
            raise ValueError(f"Material CSV is missing columns: {missing}")
        for row_number, raw in enumerate(reader, start=2):
            row = {name: (raw.get(name) or "").strip() for name in REQUIRED_COLUMNS}
            if any(not row[name] for name in REQUIRED_COLUMNS):
                raise ValueError(f"Blank required material field at CSV row {row_number}")
            property_name = row["property_name"]
            if property_name not in PROPERTY_UNITS:
                raise ValueError(
                    f"Unsupported property_name {property_name!r} at row {row_number}"
                )
            if row["unit"] != PROPERTY_UNITS[property_name]:
                raise ValueError(
                    f"Wrong unit for {property_name} at CSV row {row_number}"
                )
            try:
                temperature = float(row["temperature_c"])
                value = float(row["value"])
            except ValueError as exc:
                raise ValueError(f"Invalid numeric value at CSV row {row_number}") from exc
            if not isfinite(temperature) or not isfinite(value) or value <= 0:
                raise ValueError(f"Invalid material point at CSV row {row_number}")
            key = (row["sample_id"], row["batch_id"], property_name)
            grouped.setdefault(key, []).append(row)
    if not grouped:
        raise ValueError("Material CSV contains no property data")
    curves = []
    for (sample_id, batch_id, property_name), rows in grouped.items():
        metadata_names = (
            "material_name", "material_grade", "unit", "source_title",
            "source_reference", "measurement_method", "data_quality",
            "uncertainty_note",
        )
        metadata = {name: rows[0][name] for name in metadata_names}
        if any(
            any(row[name] != metadata[name] for name in metadata_names)
            for row in rows[1:]
        ):
            raise ValueError(
                f"Material metadata changes within curve {sample_id}/{batch_id}/{property_name}"
            )
        points = tuple(sorted(
            (float(row["temperature_c"]), float(row["value"]))
            for row in rows
        ))
        curve = SandMaterialPropertyCurve(
            sample_id=sample_id,
            batch_id=batch_id,
            material_name=metadata["material_name"],
            material_grade=metadata["material_grade"],
            property_name=property_name,
            points_c_value=points,
            unit=metadata["unit"],
            source_title=metadata["source_title"],
            source_reference=metadata["source_reference"],
            measurement_method=metadata["measurement_method"],
            data_quality=metadata["data_quality"],
            uncertainty_note=metadata["uncertainty_note"],
        )
        curve.validate()
        curves.append(curve)
    return tuple(curves)
