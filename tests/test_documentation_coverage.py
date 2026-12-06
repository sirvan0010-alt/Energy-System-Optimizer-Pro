"""Keep the Czech source-module guide synchronized with the ESO package."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_every_eso_python_module_is_listed_in_the_czech_module_guide():
    guide_path = ROOT / "docs" / "PRUVODCE_MODULY_CZ.md"
    guide = guide_path.read_text(encoding="utf-8")
    modules = sorted(
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "eso").rglob("*.py")
    )

    missing = [module for module in modules if f"`{module}`" not in guide]
    assert not missing, f"Add these source files to the Czech module guide: {missing}"


def test_readme_links_to_the_czech_documentation_standard_and_module_guide():
    readme = (ROOT / "README_CS.md").read_text(encoding="utf-8")
    assert "docs/STANDARD_DOKUMENTACE_CZ.md" in readme
    assert "docs/PRUVODCE_MODULY_CZ.md" in readme
    assert "docs/AUTOMATION_INTEGRATION_CZ.md" in readme
