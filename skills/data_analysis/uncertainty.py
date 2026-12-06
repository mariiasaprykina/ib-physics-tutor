from dataclasses import dataclass
import math

from scipy.optimize import linprog

from .dataset import ExperimentalDataset


@dataclass(frozen=True)
class GradientLine:

    slope: float
    intercept: float

    def predict(self, x: float) -> float:
        return self.slope * x + self.intercept


@dataclass(frozen=True)
class GradientUncertaintyResult:

    minimum_line: GradientLine
    maximum_line: GradientLine

    @property
    def minimum_gradient(self):
        return self.minimum_line.slope

    @property
    def maximum_gradient(self):
        return self.maximum_line.slope

    @property
    def gradient_uncertainty(self):
        return (
            self.maximum_gradient
            - self.minimum_gradient
        ) / 2


def validate_dataset(dataset):

    if len(dataset) < 2:
        raise ValueError(
            "At least two measurements are required."
        )

    for m in dataset.measurements:

        if m.dx is None or m.dy is None:
            raise ValueError(
                "Measurement uncertainties are missing."
            )


def is_acceptable_line(
    dataset: ExperimentalDataset,
    slope: float,
    intercept: float,
    tolerance: float = 1e-8
) -> bool:

    validate_dataset(dataset)

    if not (
        math.isfinite(slope)
        and math.isfinite(intercept)
    ):
        return False

    for m in dataset.measurements:

        residual = abs(
            m.y - slope * m.x - intercept
        )

        allowed = (
            m.dy + abs(slope) * m.dx
        )

        if residual > allowed + tolerance:
            return False

    return True


def solve_gradient(
    dataset,
    sign,
    maximize=False
):

    A = []
    B = []

    for m in dataset.measurements:

        A.append([
            -m.x - sign * m.dx,
            -1
        ])

        B.append(m.dy - m.y)

        A.append([
            m.x - sign * m.dx,
            1
        ])

        B.append(m.y + m.dy)

    slope_bounds = (
        (0, None)
        if sign == 1
        else (None, 0)
    )

    result = linprog(
        c=[-1 if maximize else 1, 0],
        A_ub=A,
        b_ub=B,
        bounds=[
            slope_bounds,
            (None, None)
        ],
        method="highs"
    )

    if result.status == 2:
        return None

    if result.status == 3:
        raise ValueError(
            "Gradient range is unbounded."
        )

    if not result.success:
        raise RuntimeError(result.message)

    return GradientLine(
        slope=float(result.x[0]),
        intercept=float(result.x[1])
    )


def calculate_gradient_uncertainty(
    dataset: ExperimentalDataset
) -> GradientUncertaintyResult:

    validate_dataset(dataset)

    minimum_candidates = []
    maximum_candidates = []

    for sign in (1, -1):

        minimum = solve_gradient(
            dataset, sign, maximize=False
        )

        maximum = solve_gradient(
            dataset, sign, maximize=True
        )

        if minimum is not None:
            minimum_candidates.append(minimum)

        if maximum is not None:
            maximum_candidates.append(maximum)

    if not minimum_candidates or not maximum_candidates:

        raise ValueError(
            "No straight line intersects all "
            "uncertainty rectangles."
        )

    minimum_line = min(
        minimum_candidates,
        key=lambda line: line.slope
    )

    maximum_line = max(
        maximum_candidates,
        key=lambda line: line.slope
    )

    return GradientUncertaintyResult(
        minimum_line=minimum_line,
        maximum_line=maximum_line
    )
