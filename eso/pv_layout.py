"""Rectangular PV module packing for a single unobstructed roof or ground plane.

This is a geometry-only screening tool. It maximizes installed DC nameplate
power from user-supplied module dimensions and rating; it does not infer
structural capacity, fire access, shading, wind loading, electrical strings,
MPPT limits, setbacks required by local rules or permitting constraints.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import floor, isfinite


@dataclass(frozen=True)
class PVModuleGeometry:
    model: str
    width_m: float
    height_m: float
    rated_power_w: float
    source_reference: str
    data_quality: str = "USER_OR_MANUFACTURER_INPUT"

    @property
    def area_m2(self) -> float:
        return self.width_m * self.height_m

    @property
    def stc_efficiency_fraction(self) -> float:
        """Nameplate efficiency inferred at 1000 W/m² STC irradiance."""
        return self.rated_power_w / (self.area_m2 * 1000.0)

    def validate(self) -> None:
        if not self.model.strip() or not self.source_reference.strip():
            raise ValueError("Module model and source reference are required")
        for name in ("width_m", "height_m", "rated_power_w"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and > 0")
        if self.stc_efficiency_fraction > 1.0:
            raise ValueError("PV module STC efficiency cannot exceed 100%")
        if self.data_quality not in {
            "MANUFACTURER_DATASHEET", "USER_OR_MANUFACTURER_INPUT",
            "ASSUMED_SCREENING",
        }:
            raise ValueError("Unsupported module data quality")


@dataclass(frozen=True)
class PVPlane:
    width_m: float
    height_m: float
    edge_setback_m: float = 0.0
    module_gap_m: float = 0.02
    plane_id: str = "plane_1"
    surface_tilt_deg: float = 30.0
    surface_azimuth_deg: float = 180.0

    def validate(self) -> None:
        for name in ("width_m", "height_m", "edge_setback_m", "module_gap_m"):
            value = getattr(self, name)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if self.width_m <= 0 or self.height_m <= 0:
            raise ValueError("PV plane dimensions must be > 0")
        if not self.plane_id.strip():
            raise ValueError("PV plane ID must not be empty")
        if not isfinite(self.surface_tilt_deg) or not 0 <= self.surface_tilt_deg <= 90:
            raise ValueError("PV plane tilt must be in [0, 90]")
        if (
            not isfinite(self.surface_azimuth_deg)
            or not 0 <= self.surface_azimuth_deg <= 360
        ):
            raise ValueError("PV plane azimuth must be in [0, 360]")
        if 2 * self.edge_setback_m >= min(self.width_m, self.height_m):
            raise ValueError("Edge setbacks leave no usable plane")


@dataclass(frozen=True)
class PVLayoutResult:
    module_model: str
    orientation: str
    plane_id: str
    surface_tilt_deg: float
    surface_azimuth_deg: float
    columns: int
    rows: int
    module_count: int
    installed_dc_kwp: float
    module_area_m2: float
    usable_plane_area_m2: float
    plane_utilization_fraction: float
    occupied_width_m: float
    occupied_height_m: float
    source_reference: str
    data_quality: str
    limitations: tuple[str, ...]


def _count(span_m: float, module_span_m: float, gap_m: float) -> int:
    if span_m < module_span_m:
        return 0
    return max(0, floor((span_m + gap_m) / (module_span_m + gap_m) + 1e-12))


def layout_pv_modules(module: PVModuleGeometry, plane: PVPlane) -> PVLayoutResult:
    """Find the best portrait/landscape rectangular grid on a clear plane."""
    module.validate()
    plane.validate()
    usable_w = plane.width_m - 2 * plane.edge_setback_m
    usable_h = plane.height_m - 2 * plane.edge_setback_m
    candidates = []
    for orientation, module_w, module_h in (
        ("portrait", module.width_m, module.height_m),
        ("landscape", module.height_m, module.width_m),
    ):
        columns = _count(usable_w, module_w, plane.module_gap_m)
        rows = _count(usable_h, module_h, plane.module_gap_m)
        count = columns * rows
        occupied_w = (
            columns * module_w + max(0, columns - 1) * plane.module_gap_m
        )
        occupied_h = rows * module_h + max(0, rows - 1) * plane.module_gap_m
        candidates.append((
            count, count * module.rated_power_w, orientation, columns, rows,
            occupied_w, occupied_h,
        ))
    best = max(candidates, key=lambda x: (x[1], x[0], x[2] == "portrait"))
    count, power_w, orientation, columns, rows, occupied_w, occupied_h = best
    usable_area = usable_w * usable_h
    module_area = module.width_m * module.height_m * count
    return PVLayoutResult(
        module_model=module.model,
        orientation=orientation,
        plane_id=plane.plane_id,
        surface_tilt_deg=plane.surface_tilt_deg,
        surface_azimuth_deg=plane.surface_azimuth_deg,
        columns=columns,
        rows=rows,
        module_count=count,
        installed_dc_kwp=power_w / 1000.0,
        module_area_m2=module_area,
        usable_plane_area_m2=usable_area,
        plane_utilization_fraction=module_area / usable_area,
        occupied_width_m=occupied_w,
        occupied_height_m=occupied_h,
        source_reference=module.source_reference,
        data_quality=module.data_quality,
        limitations=(
            "Obdélníková plocha bez překážek; vikýře, komíny, světlíky a stínění nejsou modelovány.",
            "Okrajový odstup a mezera mezi moduly jsou vstupní hodnoty, nikoli automaticky ověřené normové požadavky.",
            "Není ověřena únosnost střechy, zatížení větrem/sněhem, požární přístup ani statika konstrukce.",
            "Nejsou ověřeny stringy, napětí, proudy, MPPT, střídač ani kabelové ztráty.",
            "Výsledek maximalizuje počet stejných modulů, ne roční výrobu ani ekonomickou návratnost.",
        ),
    )



def compare_pv_module_layouts(
    modules: tuple[PVModuleGeometry, ...],
    plane: PVPlane,
) -> tuple[PVLayoutResult, ...]:
    """Rank supplied module products by achievable DC nameplate on one plane."""
    if not modules:
        raise ValueError("At least one PV module is required")
    results = tuple(layout_pv_modules(module, plane) for module in modules)
    return tuple(sorted(
        results,
        key=lambda result: (
            result.installed_dc_kwp,
            result.module_count,
            result.plane_utilization_fraction,
        ),
        reverse=True,
    ))



@dataclass(frozen=True)
class PVArrayLayoutResult:
    module_model: str
    plane_layouts: tuple[PVLayoutResult, ...]
    total_module_count: int
    total_installed_dc_kwp: float
    total_module_area_m2: float


def layout_pv_array(
    module: PVModuleGeometry,
    planes: tuple[PVPlane, ...],
) -> PVArrayLayoutResult:
    """Combine independent rectangular roof/ground planes using one module type."""
    module.validate()
    if not planes:
        raise ValueError("At least one PV plane is required")
    plane_ids = [plane.plane_id for plane in planes]
    if len(set(plane_ids)) != len(plane_ids):
        raise ValueError("PV plane IDs must be unique")
    layouts = tuple(layout_pv_modules(module, plane) for plane in planes)
    return PVArrayLayoutResult(
        module_model=module.model,
        plane_layouts=layouts,
        total_module_count=sum(layout.module_count for layout in layouts),
        total_installed_dc_kwp=sum(
            layout.installed_dc_kwp for layout in layouts
        ),
        total_module_area_m2=sum(layout.module_area_m2 for layout in layouts),
    )
