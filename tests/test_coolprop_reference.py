"""Independent thermophysical reference checks using CoolProp.

These tests compare the project's source-table air properties with an
independent equation-of-state implementation and quantify the screening
water-property defaults used by the stratified tank. They do not turn
screening inputs into certified product data.
"""
from __future__ import annotations

import pytest

from eso.air_properties import air_properties_at_temperature
from eso.water_tank_stratified import StratifiedWaterTankSpec

try:
    from CoolProp.CoolProp import PropsSI
except ImportError:
    PropsSI = None

pytestmark = pytest.mark.skipif(
    PropsSI is None,
    reason="Install the optional validation extra: pip install -e '.[validation]'",
)


@pytest.mark.parametrize("temperature_k", (300.0, 500.0, 800.0))
def test_source_driven_air_table_is_consistent_with_coolprop(temperature_k: float):
    """NRCan tabulation and CoolProp HEOS-Air should agree within 3%."""
    pressure_pa = 101_325.0
    source = air_properties_at_temperature(temperature_k, pressure_pa)
    reference = {
        "density_kg_m3": PropsSI("D", "T", temperature_k, "P", pressure_pa, "Air"),
        "specific_heat_j_kg_k": PropsSI("C", "T", temperature_k, "P", pressure_pa, "Air"),
        "dynamic_viscosity_pa_s": PropsSI("V", "T", temperature_k, "P", pressure_pa, "Air"),
        "thermal_conductivity_w_m_k": PropsSI("L", "T", temperature_k, "P", pressure_pa, "Air"),
    }
    for field, expected in reference.items():
        assert getattr(source, field) == pytest.approx(expected, rel=0.03), field


@pytest.mark.parametrize("temperature_c", (20.0, 60.0, 80.0))
def test_stratified_tank_water_defaults_are_screening_close_to_coolprop(
    temperature_c: float,
):
    """Expose the error envelope of rho=1000 kg/m3 and cp=4.186 kJ/kg/K."""
    temperature_k = temperature_c + 273.15
    pressure_pa = 101_325.0
    density = PropsSI("D", "T", temperature_k, "P", pressure_pa, "Water")
    cp_kj_kg_k = PropsSI("C", "T", temperature_k, "P", pressure_pa, "Water") / 1000.0

    # These are deliberate screening defaults in the model, not claims that
    # water density and heat capacity are constant in a real tank.
    spec = StratifiedWaterTankSpec(
        volume_litres=1000.0,
        node_count=2,
        minimum_temperature_c=10.0,
        maximum_temperature_c=90.0,
        initial_node_temperatures_c=(temperature_c, temperature_c),
    )
    assert spec.water_density_kg_m3 == pytest.approx(density, rel=0.035)
    assert spec.specific_heat_kj_kg_k == pytest.approx(cp_kj_kg_k, rel=0.005)
