"""Strict CSV ingestion and validation for sand-battery experiments.

Raw measurement files are read-only inputs. Missing measurements remain None;
they are never coerced to zero. This module validates data and computes model
error metrics but does not fit physical parameters without an explicit model
and identifiable experiment design.
"""
from __future__ import annotations

import csv
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite, sqrt
from pathlib import Path


REQUIRED_COLUMNS = (
    "experiment_id",
    "timestamp_utc",
    "elapsed_s",
    "inlet_air_temperature_c",
    "outlet_air_temperature_c",
    "ambient_temperature_c",
    "air_mass_flow_kg_s",
    "bed_differential_pressure_pa",
    "heater_electrical_power_kw",
    "fan_electrical_power_kw",
    "moisture_mass_fraction",
    "fan_running",
    "heater_enabled",
)
NUMERIC_COLUMNS = (
    "elapsed_s",
    "inlet_air_temperature_c",
    "outlet_air_temperature_c",
    "ambient_temperature_c",
    "air_mass_flow_kg_s",
    "bed_differential_pressure_pa",
    "heater_electrical_power_kw",
    "fan_electrical_power_kw",
    "moisture_mass_fraction",
)
BOOLEAN_COLUMNS = ("fan_running", "heater_enabled")


@dataclass(frozen=True)
class CalibrationRow:
    experiment_id: str
    timestamp_utc: datetime
    values: dict[str, float | bool | str | None]


@dataclass(frozen=True)
class CalibrationDataset:
    rows: tuple[CalibrationRow, ...]
    bed_temperature_columns: tuple[str, ...]
    source_path: str

    @property
    def experiment_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.experiment_id for row in self.rows}))


@dataclass(frozen=True)
class ErrorMetrics:
    sample_count: int
    mae: float
    rmse: float
    bias: float
    maximum_absolute_error: float


def _parse_boolean(value: str, column: str, row_number: int) -> bool:
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Invalid boolean in {column} at CSV row {row_number}")


def load_calibration_csv(path: str | Path) -> CalibrationDataset:
    """Load and strictly validate one or more complete experiment runs."""
    source = Path(path)
    with source.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = tuple(reader.fieldnames or ())
        missing = [column for column in REQUIRED_COLUMNS if column not in columns]
        if missing:
            raise ValueError(f"Calibration CSV is missing required columns: {missing}")
        bed_columns = tuple(
            column for column in columns if column.startswith("bed_T") and column.endswith("_c")
        )
        if not bed_columns:
            raise ValueError("Calibration CSV requires at least one bed_Txx_c sensor column")
        rows: list[CalibrationRow] = []
        previous_by_experiment: dict[str, tuple[datetime, float]] = {}
        for row_number, raw in enumerate(reader, start=2):
            experiment_id = (raw.get("experiment_id") or "").strip()
            if not experiment_id:
                raise ValueError(f"Missing experiment_id at CSV row {row_number}")
            timestamp_text = (raw.get("timestamp_utc") or "").strip()
            try:
                timestamp = datetime.fromisoformat(
                    timestamp_text.replace("Z", "+00:00")
                )
            except ValueError as exc:
                raise ValueError(
                    f"Invalid ISO-8601 timestamp at CSV row {row_number}"
                ) from exc
            if timestamp.tzinfo is None:
                raise ValueError(
                    f"timestamp_utc must include timezone at CSV row {row_number}"
                )
            values: dict[str, float | bool | str | None] = {}
            for column in NUMERIC_COLUMNS + bed_columns:
                raw_value = (raw.get(column) or "").strip()
                if not raw_value:
                    values[column] = None
                    continue
                try:
                    value = float(raw_value)
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid number in {column} at CSV row {row_number}"
                    ) from exc
                if not isfinite(value):
                    raise ValueError(
                        f"Non-finite number in {column} at CSV row {row_number}"
                    )
                values[column] = value
            for column in BOOLEAN_COLUMNS:
                raw_value = (raw.get(column) or "").strip()
                values[column] = (
                    None if not raw_value
                    else _parse_boolean(raw_value, column, row_number)
                )
            if values["elapsed_s"] is None or values["elapsed_s"] < 0:
                raise ValueError(f"elapsed_s must be present and >= 0 at row {row_number}")
            for column in (
                "air_mass_flow_kg_s",
                "bed_differential_pressure_pa",
                "heater_electrical_power_kw",
                "fan_electrical_power_kw",
                "moisture_mass_fraction",
            ):
                value = values[column]
                if value is not None and value < 0:
                    raise ValueError(f"{column} must be >= 0 at row {row_number}")
            if (
                values["moisture_mass_fraction"] is not None
                and values["moisture_mass_fraction"] > 1
            ):
                raise ValueError(
                    f"moisture_mass_fraction must be a mass fraction in [0,1] at row {row_number}"
                )
            elapsed = float(values["elapsed_s"])
            previous = previous_by_experiment.get(experiment_id)
            if previous is not None and (
                timestamp <= previous[0] or elapsed <= previous[1]
            ):
                raise ValueError(
                    f"Timestamps and elapsed_s must increase within experiment "
                    f"{experiment_id!r} (CSV row {row_number})"
                )
            previous_by_experiment[experiment_id] = (timestamp, elapsed)
            rows.append(CalibrationRow(experiment_id, timestamp, values))
    if not rows:
        raise ValueError("Calibration CSV contains no measurement rows")
    return CalibrationDataset(tuple(rows), bed_columns, str(source))


def validate_run_partition(
    calibration_experiment_ids: Sequence[str],
    validation_experiment_ids: Sequence[str],
) -> None:
    """Ensure whole experiment runs, not individual rows, are separated."""
    calibration = set(calibration_experiment_ids)
    validation = set(validation_experiment_ids)
    if not calibration or not validation:
        raise ValueError("Both calibration and validation run sets must be non-empty")
    overlap = calibration & validation
    if overlap:
        raise ValueError(f"Calibration and validation runs overlap: {sorted(overlap)}")


def calculate_error_metrics(
    measured: Sequence[float | None],
    predicted: Sequence[float | None],
) -> ErrorMetrics:
    """Calculate MAE, RMSE, bias and maximum absolute error on paired values."""
    if len(measured) != len(predicted):
        raise ValueError("Measured and predicted series must have equal lengths")
    errors = [
        float(model) - float(reference)
        for reference, model in zip(measured, predicted)
        if reference is not None and model is not None
    ]
    if not errors:
        raise ValueError("No paired measured/predicted values are available")
    if any(not isfinite(value) for value in errors):
        raise ValueError("Error series contains non-finite values")
    return ErrorMetrics(
        sample_count=len(errors),
        mae=sum(abs(value) for value in errors) / len(errors),
        rmse=sqrt(sum(value * value for value in errors) / len(errors)),
        bias=sum(errors) / len(errors),
        maximum_absolute_error=max(abs(value) for value in errors),
    )
