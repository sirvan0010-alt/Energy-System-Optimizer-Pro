"""Material-specific heat-capacity data and enthalpy utilities for sand storage."""

from dataclasses import dataclass


def _is_finite(value: float) -> bool:
    return abs(value) < float("inf")


def _adjacent_pairs(points):
    for index in range(len(points) - 1):
        yield points[index], points[index + 1]


DATA_QUALITY_LEVELS = frozenset({
    "MEASURED_SOURCE",
    "GRAPH_DIGITIZED_APPROXIMATE",
    "ASSUMED_SCREENING",
})


@dataclass(frozen=True)
class SandHeatCapacityCurve:
    """A bounded cp(T) dataset with traceable material and source metadata.

    Temperatures are in degrees Celsius and heat capacity in kJ/(kg K).
    Enthalpy is returned relative to the curve's minimum temperature.
    """

    material_name: str
    material_grade: str
    points_c_kj_kg_k: tuple[tuple[float, float], ...]
    source_title: str
    source_reference: str
    measurement_method: str
    data_quality: str
    uncertainty_note: str

    def __post_init__(self) -> None:
        for name in (
            "material_name",
            "material_grade",
            "source_title",
            "source_reference",
            "measurement_method",
            "uncertainty_note",
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty")
        if self.data_quality not in DATA_QUALITY_LEVELS:
            raise ValueError(
                f"data_quality must be one of {sorted(DATA_QUALITY_LEVELS)}"
            )
        if len(self.points_c_kj_kg_k) < 2:
            raise ValueError("At least two cp(T) points are required")
        previous_temperature = None
        for temperature, heat_capacity in self.points_c_kj_kg_k:
            if not _is_finite(temperature) or not _is_finite(heat_capacity):
                raise ValueError("cp(T) points must contain finite values")
            if heat_capacity <= 0:
                raise ValueError("Specific heat capacity must be > 0")
            if (
                previous_temperature is not None
                and temperature <= previous_temperature
            ):
                raise ValueError("cp(T) temperatures must be strictly increasing")
            previous_temperature = temperature

    @property
    def minimum_temperature_c(self) -> float:
        return self.points_c_kj_kg_k[0][0]

    @property
    def maximum_temperature_c(self) -> float:
        return self.points_c_kj_kg_k[-1][0]

    def _check_temperature(self, temperature_c: float) -> None:
        if not _is_finite(temperature_c):
            raise ValueError("temperature_c must be finite")
        if not self.minimum_temperature_c <= temperature_c <= self.maximum_temperature_c:
            raise ValueError(
                "Temperature is outside the cp(T) dataset range "
                f"[{self.minimum_temperature_c}, {self.maximum_temperature_c}] °C"
            )

    def specific_heat_kj_kg_k(self, temperature_c: float) -> float:
        """Linearly interpolate cp(T); extrapolation is deliberately forbidden."""
        self._check_temperature(temperature_c)
        points = self.points_c_kj_kg_k
        if temperature_c == points[-1][0]:
            return points[-1][1]
        for (t0, cp0), (t1, cp1) in _adjacent_pairs(points):
            if t0 <= temperature_c <= t1:
                fraction = (temperature_c - t0) / (t1 - t0)
                return cp0 + fraction * (cp1 - cp0)
        raise ValueError("Could not interpolate cp(T) inside the declared range")

    def specific_enthalpy_kj_kg(self, temperature_c: float) -> float:
        """Integrate piecewise-linear cp(T) from the dataset minimum temperature."""
        self._check_temperature(temperature_c)
        if temperature_c == self.minimum_temperature_c:
            return 0.0

        enthalpy = 0.0
        for (t0, cp0), (t1, cp1) in _adjacent_pairs(self.points_c_kj_kg_k):
            if temperature_c >= t1:
                enthalpy += (cp0 + cp1) * 0.5 * (t1 - t0)
                continue
            if temperature_c > t0:
                cp_at_temperature = self.specific_heat_kj_kg_k(temperature_c)
                enthalpy += (
                    (cp0 + cp_at_temperature) * 0.5 * (temperature_c - t0)
                )
            break
        return enthalpy

    def temperature_from_specific_enthalpy_kj_kg(
        self, enthalpy_kj_kg: float
    ) -> float:
        """Invert h(T) by bounded bisection without extrapolating the dataset."""
        if not _is_finite(enthalpy_kj_kg) or enthalpy_kj_kg < 0:
            raise ValueError("enthalpy_kj_kg must be finite and >= 0")
        maximum_enthalpy = self.specific_enthalpy_kj_kg(
            self.maximum_temperature_c
        )
        if enthalpy_kj_kg > maximum_enthalpy:
            raise ValueError(
                "Enthalpy is outside the cp(T) dataset's supported range"
            )
        low = self.minimum_temperature_c
        high = self.maximum_temperature_c
        for _ in range(80):
            midpoint = (low + high) * 0.5
            if self.specific_enthalpy_kj_kg(midpoint) < enthalpy_kj_kg:
                low = midpoint
            else:
                high = midpoint
        return (low + high) * 0.5


def constant_cp_screening_curve(
    specific_heat_kj_kg_k: float,
    minimum_temperature_c: float,
    maximum_temperature_c: float,
    *,
    material_name: str = "Generic sand",
    material_grade: str = "Unspecified",
) -> SandHeatCapacityCurve:
    """Represent a legacy constant-cp assumption with explicit provenance."""
    if (
        not _is_finite(specific_heat_kj_kg_k)
        or specific_heat_kj_kg_k <= 0
        or not _is_finite(minimum_temperature_c)
        or not _is_finite(maximum_temperature_c)
        or maximum_temperature_c <= minimum_temperature_c
    ):
        raise ValueError("Invalid constant-cp screening curve parameters")
    return SandHeatCapacityCurve(
        material_name=material_name,
        material_grade=material_grade,
        points_c_kj_kg_k=(
            (minimum_temperature_c, specific_heat_kj_kg_k),
            (maximum_temperature_c, specific_heat_kj_kg_k),
        ),
        source_title="Legacy model screening assumption",
        source_reference="Internal assumption; no supplier certificate or measured dataset",
        measurement_method="Assumed constant value",
        data_quality="ASSUMED_SCREENING",
        uncertainty_note=(
            "Not a measured material property; retain only for backward-compatible "
            "screening comparisons."
        ),
    )


@dataclass(frozen=True)
class SandThermalConductivityCurve:
    """A bounded, source-traceable particle conductivity curve.

    Temperatures are in °C and conductivity in W/(m K). No extrapolation is
    permitted beyond the supplied material dataset.
    """

    material_name: str
    material_grade: str
    points_c_w_m_k: tuple[tuple[float, float], ...]
    source_title: str
    source_reference: str
    measurement_method: str
    data_quality: str
    uncertainty_note: str

    def __post_init__(self) -> None:
        for name in (
            "material_name",
            "material_grade",
            "source_title",
            "source_reference",
            "measurement_method",
            "uncertainty_note",
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty")
        if self.data_quality not in DATA_QUALITY_LEVELS:
            raise ValueError(
                f"data_quality must be one of {sorted(DATA_QUALITY_LEVELS)}"
            )
        if len(self.points_c_w_m_k) < 2:
            raise ValueError("At least two conductivity points are required")
        previous_temperature = None
        for temperature, conductivity in self.points_c_w_m_k:
            if not _is_finite(temperature) or not _is_finite(conductivity):
                raise ValueError("Conductivity curve points must be finite")
            if conductivity <= 0:
                raise ValueError("Particle thermal conductivity must be > 0")
            if (
                previous_temperature is not None
                and temperature <= previous_temperature
            ):
                raise ValueError(
                    "Conductivity curve temperatures must be strictly increasing"
                )
            previous_temperature = temperature

    @property
    def minimum_temperature_c(self) -> float:
        return self.points_c_w_m_k[0][0]

    @property
    def maximum_temperature_c(self) -> float:
        return self.points_c_w_m_k[-1][0]

    def thermal_conductivity_w_m_k(self, temperature_c: float) -> float:
        """Linearly interpolate the measured/assumed curve without extrapolation."""
        if not _is_finite(temperature_c):
            raise ValueError("temperature_c must be finite")
        if not self.minimum_temperature_c <= temperature_c <= self.maximum_temperature_c:
            raise ValueError(
                "Temperature is outside the particle conductivity dataset range "
                f"[{self.minimum_temperature_c}, {self.maximum_temperature_c}] °C"
            )
        if temperature_c == self.points_c_w_m_k[-1][0]:
            return self.points_c_w_m_k[-1][1]
        for (t0, k0), (t1, k1) in _adjacent_pairs(self.points_c_w_m_k):
            if t0 <= temperature_c <= t1:
                fraction = (temperature_c - t0) / (t1 - t0)
                return k0 + fraction * (k1 - k0)
        raise ValueError(
            "Could not interpolate particle conductivity inside the declared range"
        )



@dataclass(frozen=True)
class SandBedEffectiveConductivityCurve(SandThermalConductivityCurve):
    """Measured effective conductivity of a packed bed, not intrinsic grain k."""
