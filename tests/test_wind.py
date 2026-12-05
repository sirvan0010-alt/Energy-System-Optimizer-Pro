import pytest

from eso.wind import WindTurbineSpec, simulate_wind_generation


@pytest.fixture
def turbine():
    return WindTurbineSpec(
        rated_power_kw=10,
        hub_height_m=30,
        cut_in_speed_m_s=3,
        rated_speed_m_s=12,
        cut_out_speed_m_s=25,
        power_curve_kw=(
            (0, 0), (3, 0), (5, 1), (8, 5), (12, 10), (20, 10), (25, 0),
        ),
        rotor_diameter_m=8,
    )


def test_power_curve_cut_in_rated_and_cut_out(turbine):
    result = simulate_wind_generation([2, 3, 8, 12, 25], turbine)
    assert [row.electrical_output_kw for row in result.hours] == pytest.approx(
        [0, 0, 5, 10, 0]
    )
    assert result.total_energy_kwh == pytest.approx(15)
    assert result.peak_electrical_power_kw == pytest.approx(10)


def test_hub_height_extrapolation_and_timestep(turbine):
    result = simulate_wind_generation(
        [6], turbine, timestep_hours=0.5, measurement_height_m=10,
        wind_shear_exponent=0.14,
    )
    assert result.hours[0].hub_wind_speed_m_s > 6
    assert result.total_energy_kwh == pytest.approx(
        result.hours[0].electrical_output_kw * 0.5
    )


def test_turbine_count_availability_and_downstream_losses(turbine):
    two_turbines = WindTurbineSpec(**{**turbine.__dict__, "turbine_count": 2})
    result = simulate_wind_generation(
        [12, 12], two_turbines, availability=[1, 0.5],
        downstream_electrical_loss_fraction=0.1,
    )
    assert result.hours[0].electrical_output_kw == pytest.approx(18)
    assert result.hours[1].electrical_output_kw == pytest.approx(9)
    assert result.total_energy_kwh == pytest.approx(27)


def test_capacity_factor_is_bounded_for_valid_power_curve(turbine):
    result = simulate_wind_generation([12, 12, 12, 25], turbine)
    assert result.capacity_factor == pytest.approx(0.75)


def test_rejects_bad_inputs(turbine):
    with pytest.raises(ValueError):
        simulate_wind_generation([-1], turbine)
    with pytest.raises(ValueError):
        simulate_wind_generation([5], turbine, timestep_hours=float("nan"))
    with pytest.raises(ValueError):
        simulate_wind_generation([5], turbine, availability=[1.2])
    with pytest.raises(ValueError):
        simulate_wind_generation([5], turbine, downstream_electrical_loss_fraction=1)


def test_rejects_invalid_power_curve():
    bad = WindTurbineSpec(
        rated_power_kw=5, hub_height_m=20, cut_in_speed_m_s=3,
        rated_speed_m_s=10, cut_out_speed_m_s=20,
        power_curve_kw=((0, 0), (5, 2), (5, 3), (20, 0)),
    )
    with pytest.raises(ValueError):
        bad.validate()
