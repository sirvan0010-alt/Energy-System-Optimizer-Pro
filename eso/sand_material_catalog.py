"""Evidence-graded catalog of candidate granular materials for sand storage.

Supplier figures are kept separate from thermal properties. This module does
not invent cp(T) or lambda(T) where the cited supplier source does not publish
them.
"""
from __future__ import annotations

from dataclasses import dataclass

EVERS_QUARTZ_SOURCE = (
    "https://www.evers.de/en/products/everzitr-filter-materials/"
    "filtration/quartz-sand-and-quartz-gravel/"
)
LEGACY_ASSUMPTION_SOURCE = (
    "internal://legacy-sand-screening-presets"
)


@dataclass(frozen=True)
class SandMaterialCatalogEntry:
    """One commercially specified material grade with explicit data gaps."""

    key: str
    material_name: str
    grade: str
    supplier: str
    source_reference: str
    source_data_scope: str
    grain_size_min_mm: float
    grain_size_max_mm: float
    particle_density_kg_m3: float | None
    bulk_density_min_kg_m3: float | None
    bulk_density_max_kg_m3: float | None
    sio2_mass_fraction: float | None
    al2o3_mass_fraction: float | None
    fe2o3_mass_fraction: float | None
    loss_on_ignition_mass_fraction: float | None
    specific_heat_curve_id: str | None = None
    particle_conductivity_curve_id: str | None = None
    packed_bed_conductivity_curve_id: str | None = None
    data_quality: str = "SUPPLIER_TYPICAL"
    notes: tuple[str, ...] = ()

    @property
    def thermal_design_ready(self) -> bool:
        return all((
            self.specific_heat_curve_id,
            self.particle_conductivity_curve_id,
            self.packed_bed_conductivity_curve_id,
        ))

    @property
    def missing_thermal_properties(self) -> tuple[str, ...]:
        missing = []
        if self.specific_heat_curve_id is None:
            missing.append("cp(T)")
        if self.particle_conductivity_curve_id is None:
            missing.append("lambda_particle(T)")
        if self.packed_bed_conductivity_curve_id is None:
            missing.append("lambda_effective_bed(T)")
        return tuple(missing)

    def validate(self) -> None:
        if not self.key or not self.material_name or not self.grade:
            raise ValueError("Material key, name and grade must not be empty")
        if not self.source_reference or not self.source_data_scope:
            raise ValueError("Material source and source scope are required")
        if self.grain_size_min_mm <= 0 or self.grain_size_max_mm <= self.grain_size_min_mm:
            raise ValueError("Invalid grain-size interval")
        if self.particle_density_kg_m3 is not None and self.particle_density_kg_m3 <= 0:
            raise ValueError("Particle density must be > 0")
        if (
            self.bulk_density_min_kg_m3 is not None
            and self.bulk_density_max_kg_m3 is not None
            and not 0 < self.bulk_density_min_kg_m3 <= self.bulk_density_max_kg_m3
        ):
            raise ValueError("Invalid bulk-density range")
        for value in (
            self.sio2_mass_fraction,
            self.al2o3_mass_fraction,
            self.fe2o3_mass_fraction,
            self.loss_on_ignition_mass_fraction,
        ):
            if value is not None and not 0 <= value <= 1:
                raise ValueError("Composition fractions must be in [0, 1]")


_COMMON_EVERS_DATA = {
    "supplier": "EVERS GmbH & Co. KG",
    "source_reference": EVERS_QUARTZ_SOURCE,
    "source_data_scope": (
        "Supplier-published typical values for its quartz sand product range; "
        "not a batch certificate and not grade-specific thermal characterization."
    ),
    "particle_density_kg_m3": 2650.0,
    "bulk_density_min_kg_m3": 1400.0,
    "bulk_density_max_kg_m3": 1600.0,
    "sio2_mass_fraction": 0.970,
    "al2o3_mass_fraction": 0.011,
    "fe2o3_mass_fraction": 0.003,
    "loss_on_ignition_mass_fraction": 0.002,
    "data_quality": "SUPPLIER_TYPICAL",
    "notes": (
        "Zrnitost je specifikace filtračního výrobku, nikoli optimalizace pro tepelný zásobník.",
        "Dodavatel nepublikuje cp(T), intrinsickou lambda(T) ani lambda_eff(T) naplněného lože.",
        "Sypná hustota je rozsah 1400–1600 kg/m3; konkrétní hodnota závisí na frakci a způsobu plnění.",
    ),
}

SAND_MATERIAL_CATALOG = {
    "evers_quartz_0_4_0_8": SandMaterialCatalogEntry(
        key="evers_quartz_0_4_0_8",
        material_name="Křemičitý filtrační písek EVERS",
        grade="0,4–0,8 mm",
        grain_size_min_mm=0.4,
        grain_size_max_mm=0.8,
        **_COMMON_EVERS_DATA,
    ),
    "evers_quartz_1_0_1_6": SandMaterialCatalogEntry(
        key="evers_quartz_1_0_1_6",
        material_name="Křemičitý filtrační písek EVERS",
        grade="1,0–1,6 mm",
        grain_size_min_mm=1.0,
        grain_size_max_mm=1.6,
        **_COMMON_EVERS_DATA,
    ),
    "evers_quartz_2_0_3_15": SandMaterialCatalogEntry(
        key="evers_quartz_2_0_3_15",
        material_name="Křemičitý filtrační písek EVERS",
        grade="2,0–3,15 mm",
        grain_size_min_mm=2.0,
        grain_size_max_mm=3.15,
        **_COMMON_EVERS_DATA,
    ),
    "legacy_coarse_silica_0_8_2": SandMaterialCatalogEntry(
        key="legacy_coarse_silica_0_8_2",
        material_name="Obecný křemičitý písek",
        grade="0,8–2,0 mm",
        supplier="Neuveden — původní screeningový preset",
        source_reference=LEGACY_ASSUMPTION_SOURCE,
        source_data_scope=(
            "Legacy model assumption only; not a supplier specification or "
            "material certificate. Bulk density 1600 kg/m3 is retained solely "
            "for backward-compatible preliminary calculations."
        ),
        grain_size_min_mm=0.8,
        grain_size_max_mm=2.0,
        particle_density_kg_m3=None,
        bulk_density_min_kg_m3=1600.0,
        bulk_density_max_kg_m3=1600.0,
        sio2_mass_fraction=None,
        al2o3_mass_fraction=None,
        fe2o3_mass_fraction=None,
        loss_on_ignition_mass_fraction=None,
        data_quality="ASSUMED_SCREENING",
        notes=("Předpoklad převzatý z původního návrháře; vyžaduje nahrazení daty dodavatele.",),
    ),
    "legacy_silica_grit_2_5": SandMaterialCatalogEntry(
        key="legacy_silica_grit_2_5",
        material_name="Obecný křemičitý granulát",
        grade="2–5 mm",
        supplier="Neuveden — původní screeningový preset",
        source_reference=LEGACY_ASSUMPTION_SOURCE,
        source_data_scope=(
            "Legacy model assumption only; not a supplier specification or "
            "material certificate. Bulk density 1600 kg/m3 is retained solely "
            "for backward-compatible preliminary calculations."
        ),
        grain_size_min_mm=2.0,
        grain_size_max_mm=5.0,
        particle_density_kg_m3=None,
        bulk_density_min_kg_m3=1600.0,
        bulk_density_max_kg_m3=1600.0,
        sio2_mass_fraction=None,
        al2o3_mass_fraction=None,
        fe2o3_mass_fraction=None,
        loss_on_ignition_mass_fraction=None,
        data_quality="ASSUMED_SCREENING",
        notes=("Předpoklad převzatý z původního návrháře; vyžaduje nahrazení daty dodavatele.",),
    ),
}

for _entry in SAND_MATERIAL_CATALOG.values():
    _entry.validate()


def get_sand_material_catalog_entry(key: str) -> SandMaterialCatalogEntry:
    try:
        return SAND_MATERIAL_CATALOG[key]
    except KeyError as exc:
        raise ValueError(f"Unknown sand material catalog key: {key}") from exc


def list_sand_material_catalog() -> tuple[SandMaterialCatalogEntry, ...]:
    return tuple(SAND_MATERIAL_CATALOG.values())
