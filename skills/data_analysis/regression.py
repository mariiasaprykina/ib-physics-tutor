from dataclasses import dataclass
from typing import Optional
import math

from .dataset import ExperimentalDataset


@dataclass(frozen=True)
class LinearRegressionResult:

    slope: float
    intercept: float
    r_squared: Optional[float]

    slope_uncertainty: Optional[float]
    intercept_uncertainty: Optional[float]
    residual_standard_error: Optional[float]

    residuals: tuple[float, ...]
    predicted_values: tuple[float, ...]

    sample_size: int

    def predict(self, x: float) -> float:

        return self.slope * x + self.intercept

    def to_dict(self):

        return {
            "slope": self.slope,
            "intercept": self.intercept,
            "r_squared": self.r_squared,
            "slope_uncertainty":
                self.slope_uncertainty,
            "intercept_uncertainty":
                self.intercept_uncertainty,
            "residual_standard_error":
                self.residual_standard_error,
            "residuals": list(self.residuals),
            "predicted_values":
                list(self.predicted_values),
            "sample_size": self.sample_size
        }


def linear_regression(
    dataset: ExperimentalDataset
) -> LinearRegressionResult:

    x = dataset.get_x()
    y = dataset.get_y()

    n = len(x)

    if n < 2:
        raise ValueError(
            "At least two measurements are required."
        )

    mean_x = math.fsum(x) / n
    mean_y = math.fsum(y) / n

    sxx = math.fsum(
        (xi - mean_x) ** 2
        for xi in x
    )

    sxy = math.fsum(
        (xi - mean_x) * (yi - mean_y)
        for xi, yi in zip(x, y)
    )

    syy = math.fsum(
        (yi - mean_y) ** 2
        for yi in y
    )

    if sxx == 0:
        raise ValueError(
            "Independent variable must vary."
        )

    slope = sxy / sxx
    intercept = mean_y - slope * mean_x

    predicted = tuple(
        slope * xi + intercept
        for xi in x
    )

    residuals = tuple(
        yi - prediction
        for yi, prediction in zip(y, predicted)
    )

    sse = math.fsum(
        residual ** 2
        for residual in residuals
    )

    r_squared = (
        1 - sse / syy
        if syy > 0
        else None
    )

    slope_uncertainty = None
    intercept_uncertainty = None
    residual_standard_error = None

    if n > 2:

        variance = sse / (n - 2)

        residual_standard_error = math.sqrt(
            variance
        )

        slope_uncertainty = math.sqrt(
            variance / sxx
        )

        intercept_uncertainty = math.sqrt(
            variance * (
                1 / n + mean_x ** 2 / sxx
            )
        )

    return LinearRegressionResult(
        slope=slope,
        intercept=intercept,
        r_squared=r_squared,
        slope_uncertainty=slope_uncertainty,
        intercept_uncertainty=intercept_uncertainty,
        residual_standard_error=residual_standard_error,
        residuals=residuals,
        predicted_values=predicted,
        sample_size=n
    )
