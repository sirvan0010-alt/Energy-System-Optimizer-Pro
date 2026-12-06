import pytest

from eso.battery_aging import BatteryAgingSpec, simulate_battery_aging


def _spec(**overrides):
    values = {
        "nominal_capacity_kwh": 10.0,
        "calendar_fade_fraction_per_year": 0.01,
        "cycle_fade_fraction_per_efc": 0.0001,
        "reference_temperature_c": 25.0,
        "temperature_factor_per_10c": 2.0,
        "end_of_life_capacity_fraction": 0.8,
        "source_reference": "test fixture; not a product claim",
        "data_quality": "ASSUMED_SCREENING",
    }
    values.update(overrides)
    return BatteryAgingSpec(**values)


def test_battery_aging_reports_cycle_and_calendar_fade_separately():
    result = simulate_battery_aging((1000, 1000), (25, 25), _spec())
    first = result.years[0]
    assert first.equivalent_full_cycles == pytest.approx(100)
    assert first.cycle_fade_fraction == pytest.approx(0.01)
    assert first.calendar_fade_fraction == pytest.approx(0.01)
    assert first.capacity_end_kwh == pytest.approx(9.8)
    assert result.final_capacity_kwh < first.capacity_end_kwh
    assert result.end_of_life_year is None
    assert result.data_quality == "ASSUMED_SCREENING"


def test_battery_aging_temperature_factor_changes_calendar_fade():
    cool = simulate_battery_aging((0,), (15,), _spec()).years[0]
    reference = simulate_battery_aging((0,), (25,), _spec()).years[0]
    hot = simulate_battery_aging((0,), (35,), _spec()).years[0]
    assert cool.calendar_fade_fraction < reference.calendar_fade_fraction
    assert hot.calendar_fade_fraction > reference.calendar_fade_fraction


def test_battery_aging_detects_end_of_life():
    spec = _spec(
        calendar_fade_fraction_per_year=0.15,
        cycle_fade_fraction_per_efc=0.001,
    )
    result = simulate_battery_aging((1000,) * 5, (25,) * 5, spec)
    assert result.end_of_life_year is not None
    assert result.years[result.end_of_life_year - 1].reached_end_of_life


def test_battery_aging_rejects_missing_provenance_and_bad_series():
    with pytest.raises(ValueError, match="source_reference"):
        simulate_battery_aging((0,), (25,), _spec(source_reference=""))
    with pytest.raises(ValueError, match="series must match"):
        simulate_battery_aging((0, 1), (25,), _spec())
    with pytest.raises(ValueError, match="must be >= 0"):
        simulate_battery_aging((-1,), (25,), _spec())
