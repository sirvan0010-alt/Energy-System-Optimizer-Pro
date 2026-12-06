import pytest

from eso.pv_layout import (
    PVArrayLayoutResult,
    PVModuleGeometry,
    PVPlane,
    compare_pv_module_layouts,
    layout_pv_array,
    layout_pv_modules,
)


def test_layout_selects_orientation_with_more_installed_dc_power():
    module = PVModuleGeometry(
        model="Example 450 W module",
        width_m=1.1,
        height_m=1.8,
        rated_power_w=450,
        source_reference="test fixture only",
        data_quality="ASSUMED_SCREENING",
    )
    plane = PVPlane(width_m=10, height_m=6, edge_setback_m=0.3, module_gap_m=0.02)
    result = layout_pv_modules(module, plane)
    assert result.orientation == "landscape"
    assert result.module_count == 20
    assert result.installed_dc_kwp == pytest.approx(9.0)
    assert result.columns == 5
    assert result.rows == 4
    assert 0 < result.plane_utilization_fraction <= 1


def test_layout_reports_zero_modules_when_no_module_fits():
    module = PVModuleGeometry("Large", 2.0, 3.0, 500, "fixture")
    plane = PVPlane(2.5, 3.5, edge_setback_m=0.3)
    result = layout_pv_modules(module, plane)
    assert result.module_count == 0
    assert result.installed_dc_kwp == 0


def test_layout_rejects_missing_product_provenance_and_bad_plane():
    with pytest.raises(ValueError, match="source reference"):
        layout_pv_modules(
            PVModuleGeometry("Unknown", 1.1, 1.8, 450, ""),
            PVPlane(10, 6),
        )
    with pytest.raises(ValueError, match="Edge setbacks"):
        layout_pv_modules(
            PVModuleGeometry("Known", 1.1, 1.8, 450, "datasheet"),
            PVPlane(1, 1, edge_setback_m=0.5),
        )



def test_product_comparison_ranks_modules_by_fitted_nameplate_power():
    plane = PVPlane(8.0, 4.0, edge_setback_m=0.2)
    modules = (
        PVModuleGeometry("A", 1.1, 1.8, 430, "datasheet A"),
        PVModuleGeometry("B", 1.13, 1.72, 470, "datasheet B"),
    )
    results = compare_pv_module_layouts(modules, plane)
    assert results[0].installed_dc_kwp >= results[1].installed_dc_kwp
    assert modules[0].stc_efficiency_fraction == pytest.approx(
        430 / (1.1 * 1.8 * 1000)
    )


def test_product_comparison_requires_at_least_one_module():
    with pytest.raises(ValueError, match="At least one"):
        compare_pv_module_layouts((), PVPlane(8.0, 4.0))


def test_layout_rejects_impossible_module_stc_efficiency():
    with pytest.raises(ValueError, match="cannot exceed 100%"):
        layout_pv_modules(
            PVModuleGeometry("Impossible", 1.0, 1.0, 1100, "test fixture"),
            PVPlane(10, 6),
        )


def test_layout_combines_multiple_roof_planes_with_distinct_orientation():
    module = PVModuleGeometry(
        "450 W module", 1.1, 1.8, 450, "datasheet fixture"
    )
    planes = (
        PVPlane(
            10, 4, edge_setback_m=0.2, plane_id="south",
            surface_tilt_deg=30, surface_azimuth_deg=180,
        ),
        PVPlane(
            8, 3, edge_setback_m=0.2, plane_id="east",
            surface_tilt_deg=25, surface_azimuth_deg=90,
        ),
    )
    result = layout_pv_array(module, planes)
    assert isinstance(result, PVArrayLayoutResult)
    assert result.total_module_count == sum(
        item.module_count for item in result.plane_layouts
    )
    assert result.total_installed_dc_kwp == pytest.approx(
        result.total_module_count * 0.45
    )
    assert {item.plane_id for item in result.plane_layouts} == {"south", "east"}
    assert {item.surface_azimuth_deg for item in result.plane_layouts} == {90, 180}


def test_multi_plane_layout_rejects_duplicate_ids_and_invalid_roof_orientation():
    module = PVModuleGeometry("450 W module", 1.1, 1.8, 450, "datasheet")
    with pytest.raises(ValueError, match="unique"):
        layout_pv_array(
            module,
            (PVPlane(5, 5), PVPlane(6, 6)),
        )
    with pytest.raises(ValueError, match="tilt"):
        layout_pv_array(
            module,
            (PVPlane(5, 5, plane_id="roof", surface_tilt_deg=95),),
        )
