from pathlib import Path

import pytest

from eso.sand_calibration import (
    calculate_error_metrics,
    load_calibration_csv,
    validate_run_partition,
)


HEADER = (
    "experiment_id,timestamp_utc,elapsed_s,inlet_air_temperature_c,"
    "outlet_air_temperature_c,ambient_temperature_c,air_mass_flow_kg_s,"
    "bed_differential_pressure_pa,heater_electrical_power_kw,"
    "fan_electrical_power_kw,moisture_mass_fraction,fan_running,"
    "heater_enabled,bed_T01_c\n"
)


def test_calibration_import_preserves_missing_values_and_sensor_columns(tmp_path: Path):
    path = tmp_path / "run.csv"
    path.write_text(
        HEADER
        + "run-A,2026-01-01T00:00:00Z,0,200,40,20,0.1,100,2,0.2,0.01,true,true,25\n"
        + "run-A,2026-01-01T00:00:10Z,10,200,45,20,0.1,110,2,0.2,,true,true,30\n",
        encoding="utf-8",
    )
    dataset = load_calibration_csv(path)
    assert dataset.experiment_ids == ("run-A",)
    assert dataset.bed_temperature_columns == ("bed_T01_c",)
    assert dataset.rows[1].values["moisture_mass_fraction"] is None


def test_calibration_import_rejects_non_monotonic_time(tmp_path: Path):
    path = tmp_path / "bad.csv"
    path.write_text(
        HEADER
        + "run-A,2026-01-01T00:00:10Z,10,200,40,20,0.1,100,2,0.2,0.01,true,true,25\n"
        + "run-A,2026-01-01T00:00:09Z,9,200,45,20,0.1,110,2,0.2,0.01,true,true,30\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="must increase"):
        load_calibration_csv(path)


def test_calibration_and_validation_runs_must_be_disjoint():
    validate_run_partition(["run-1", "run-2"], ["run-3"])
    with pytest.raises(ValueError, match="overlap"):
        validate_run_partition(["run-1"], ["run-1"])


def test_error_metrics_ignore_missing_pairs_and_report_bias():
    metrics = calculate_error_metrics([10.0, None, 20.0], [12.0, 15.0, 17.0])
    assert metrics.sample_count == 2
    assert metrics.mae == pytest.approx(2.5)
    assert metrics.bias == pytest.approx(-0.5)
    assert metrics.maximum_absolute_error == pytest.approx(3.0)
