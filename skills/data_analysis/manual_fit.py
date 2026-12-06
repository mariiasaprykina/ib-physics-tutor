from dataclasses import dataclass
from typing import Optional
import math

from .dataset import ExperimentalDataset
from .regression import linear_regression
from .uncertainty import (
    calculate_gradient_uncertainty
)


@dataclass(frozen=True)
class ManualFitResult:

    slope: float
    intercept: float

    total_points: int
    intersected_points: int
    missed_points: tuple[int, ...]

    coverage: float

    rmse: float
    reference_rmse: float

    slope_error: float
    intercept_error: float

    acceptable: bool
    feedback_codes: tuple[str, ...]


def evaluate_manual_line(
    dataset: ExperimentalDataset,
    slope: float,
    intercept: float
) -> ManualFitResult:

    if not (
        math.isfinite(slope)
        and math.isfinite(intercept)
    ):
        raise ValueError(
            "Line parameters must be finite."
        )

    reference = linear_regression(dataset)

    residuals = []
    missed = []
    intersected = 0

    for index, m in enumerate(
        dataset.measurements
    ):

        if m.dx is None or m.dy is None:
            raise ValueError(
                "Missing measurement uncertainty."
            )

        residual = (
            m.y - (slope * m.x + intercept)
        )

        residuals.append(residual)

        allowed = (
            m.dy + abs(slope) * m.dx
        )

        if abs(residual) <= allowed + 1e-8:
            intersected += 1
        else:
            missed.append(index)

    n = len(dataset)

    rmse = math.sqrt(
        math.fsum(r ** 2 for r in residuals) / n
    )

    reference_rmse = math.sqrt(
        math.fsum(
            r ** 2 for r in reference.residuals
        ) / n
    )

    feedback = []

    if missed:
        feedback.append(
            "missed_uncertainty_rectangles"
        )

    if all(r > 1e-8 for r in residuals):
        feedback.append("line_too_low")

    elif all(r < -1e-8 for r in residuals):
        feedback.append("line_too_high")

    if not missed:
        feedback.append(
            "consistent_with_uncertainties"
        )

    return ManualFitResult(
        slope=slope,
        intercept=intercept,
        total_points=n,
        intersected_points=intersected,
        missed_points=tuple(missed),
        coverage=intersected / n,
        rmse=rmse,
        reference_rmse=reference_rmse,
        slope_error=abs(
            slope - reference.slope
        ),
        intercept_error=abs(
            intercept - reference.intercept
        ),
        acceptable=not missed,
        feedback_codes=tuple(feedback)
    )


@dataclass(frozen=True)
class ExtremeLineResult:

    line_type: str
    submitted_gradient: float
    reference_gradient: float
    gradient_error: float
    acceptable: bool
    close_to_extreme: bool
    feedback_codes: tuple[str, ...]


def evaluate_extreme_line(
    dataset: ExperimentalDataset,
    slope: float,
    intercept: float,
    line_type: str,
    tolerance_fraction: float = 0.05
) -> ExtremeLineResult:

    if line_type not in ("minimum", "maximum"):
        raise ValueError(
            "Unknown extreme line type."
        )

    if not 0 <= tolerance_fraction <= 1:
        raise ValueError(
            "Invalid tolerance fraction."
        )

    manual = evaluate_manual_line(
        dataset, slope, intercept
    )

    bounds = calculate_gradient_uncertainty(
        dataset
    )

    target = (
        bounds.minimum_gradient
        if line_type == "minimum"
        else bounds.maximum_gradient
    )

    width = (
        bounds.maximum_gradient
        - bounds.minimum_gradient
    )

    tolerance = max(
        width * tolerance_fraction,
        1e-8
    )

    error = abs(slope - target)

    close = (
        manual.acceptable
        and error <= tolerance
    )

    feedback = list(manual.feedback_codes)

    if close:
        feedback.append(
            "extreme_gradient_achieved"
        )

    elif manual.acceptable:
        feedback.append(
            "increase_gradient"
            if line_type == "maximum"
            else "decrease_gradient"
        )

    return ExtremeLineResult(
        line_type=line_type,
        submitted_gradient=slope,
        reference_gradient=target,
        gradient_error=error,
        acceptable=manual.acceptable,
        close_to_extreme=close,
        feedback_codes=tuple(feedback)
    )


def calculate_gradient_from_points(
    x1: float,
    y1: float,
    x2: float,
    y2: float
) -> float:

    if not all(
        math.isfinite(v)
        for v in (x1, y1, x2, y2)
    ):
        raise ValueError(
            "Coordinates must be finite."
        )

    if x1 == x2:
        raise ValueError(
            "Points must have different x values."
        )

    return (y2 - y1) / (x2 - x1)


def calculate_manual_gradient_uncertainty(
    minimum_gradient: float,
    maximum_gradient: float
) -> float:

    if not all(
        math.isfinite(v)
        for v in (
            minimum_gradient,
            maximum_gradient
        )
    ):
        raise ValueError(
            "Gradients must be finite."
        )

    if maximum_gradient < minimum_gradient:
        raise ValueError(
            "Maximum gradient cannot be "
            "less than minimum gradient."
        )

    return (
        maximum_gradient - minimum_gradient
    ) / 2
