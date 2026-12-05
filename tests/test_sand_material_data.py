from pathlib import Path

import pytest

from eso.sand_material_data import load_sand_material_property_curves

HEADER = (
    "sample_id,batch_id,material_name,material_grade,property_name,"
    "temperature_c,value,unit,source_title,source_reference,"
    "measurement_method,data_quality,uncertainty_note\n"
)


def test_import_measured_particle_conductivity_curve_with_provenance(tmp_path: Path):
    path = tmp_path / "material.csv"
    metadata = (
        "sample-01,batch-2026-01,Pool filter quartz sand,0.4-0.8 mm,"
        "particle_conductivity_w_m_k"
    )
    source = (
        ",W/(m K),Lab report,LAB-2026-01,Transient plane source,"
        "MEASURED_SOURCE,Expanded uncertainty 5%"
    )
    path.write_text(
        HEADER
        + metadata + ",100,2.4" + source + "\n"
        + metadata + ",500,1.9" + source + "\n",
        encoding="utf-8",
    )
    curves = load_sand_material_property_curves(path)
    assert len(curves) == 1
    curve = curves[0].to_particle_conductivity_curve()
    assert curve.data_quality == "MEASURED_SOURCE"
    assert curve.material_grade == "0.4-0.8 mm"
    assert curve.thermal_conductivity_w_m_k(300.0) == pytest.approx(2.15)


def test_material_import_rejects_mixed_provenance_in_one_curve(tmp_path: Path):
    path = tmp_path / "mixed.csv"
    row1 = (
        "s1,b1,Quartz,0.4-0.8,particle_conductivity_w_m_k,100,2.4,"
        "W/(m K),Lab,report-1,Hot wire,MEASURED_SOURCE,5%"
    )
    row2 = row1.replace(",500,2.4,", ",500,2.0,").replace("report-1", "report-2")
    path.write_text(HEADER + row1 + "\n" + row2 + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="metadata changes"):
        load_sand_material_property_curves(path)


def test_material_import_rejects_wrong_units(tmp_path: Path):
    path = tmp_path / "unit.csv"
    row = (
        "s1,b1,Quartz,0.4-0.8,particle_conductivity_w_m_k,100,2.4,"
        "kJ/(kg K),Lab,report-1,Hot wire,MEASURED_SOURCE,5%"
    )
    path.write_text(HEADER + row + "\n" + row.replace(",100,2.4,", ",500,2.0,") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Wrong unit"):
        load_sand_material_property_curves(path)



def test_import_effective_packed_bed_curve_without_mislabeling_it_as_particle_k(tmp_path: Path):
    path = tmp_path / "effective.csv"
    header = (
        "sample_id,batch_id,material_name,material_grade,property_name,"
        "temperature_c,value,unit,source_title,source_reference,"
        "measurement_method,data_quality,uncertainty_note\n"
    )
    common = (
        "s2,b2,Quartz sand,0.4-0.8 mm,"
        "packed_bed_effective_conductivity_w_m_k"
    )
    suffix = (
        ",W/(m K),Lab report,LAB-22,Radial steady-state,"
        "MEASURED_SOURCE,Expanded uncertainty 4%"
    )
    path.write_text(
        header
        + common + ",100,0.32" + suffix + "\n"
        + common + ",500,0.48" + suffix + "\n",
        encoding="utf-8",
    )
    curves = load_sand_material_property_curves(path)
    effective = curves[0].to_effective_bed_conductivity_curve()
    assert effective.thermal_conductivity_w_m_k(300.0) == pytest.approx(0.4166666667)
    with pytest.raises(ValueError, match="not an intrinsic"):
        curves[0].to_particle_conductivity_curve()
