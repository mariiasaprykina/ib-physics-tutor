from dataclasses import dataclass
import math

from .transformations import Transformation
from .manual_fit import (
    evaluate_manual_line,
    evaluate_extreme_line
)


@dataclass(frozen=True)
class AssessmentResult:

    skill_id: str
    correct: bool
    score: float
    feedback_code: str

    def to_dict(self):

        return {
            "skill_id": self.skill_id,
            "correct": self.correct,
            "score": self.score,
            "feedback_code": self.feedback_code
        }


def assess_linearization(
    x_transform,
    y_transform,
    accepted_pairs
):

    selected = (
        Transformation(x_transform),
        Transformation(y_transform)
    )

    correct = selected in accepted_pairs

    return AssessmentResult(
        skill_id="GA.02",
        correct=correct,
        score=1.0 if correct else 0.0,
        feedback_code=(
            "correct_transformation"
            if correct
            else "review_physical_relationship"
        )
    )


def assess_numeric_answer(
    skill_id,
    submitted,
    expected,
    relative_tolerance=0.03,
    absolute_tolerance=1e-8
):

    if not all(
        math.isfinite(v)
        for v in (submitted, expected)
    ):
        raise ValueError(
            "Answers must be finite."
        )

    if (
        relative_tolerance < 0
        or absolute_tolerance < 0
    ):
        raise ValueError(
            "Tolerances must be non-negative."
        )

    correct = math.isclose(
        submitted,
        expected,
        rel_tol=relative_tolerance,
        abs_tol=absolute_tolerance
    )

    return AssessmentResult(
        skill_id=skill_id,
        correct=correct,
        score=1.0 if correct else 0.0,
        feedback_code=(
            "correct_calculation"
            if correct
            else "review_calculation"
        )
    )


def assess_best_fit(
    dataset,
    slope,
    intercept,
    max_rmse_ratio=1.5,
    absolute_tolerance=1e-8
):

    result = evaluate_manual_line(
        dataset,
        slope,
        intercept
    )

    allowed_rmse = max(
        result.reference_rmse * max_rmse_ratio,
        absolute_tolerance
    )

    correct = result.rmse <= allowed_rmse

    return AssessmentResult(
        skill_id="GA.03",
        correct=correct,
        score=1.0 if correct else 0.0,
        feedback_code=(
            "suitable_best_fit"
            if correct
            else "review_balance_of_points"
        )
    )


def assess_extreme_gradient(
    dataset,
    slope,
    intercept,
    line_type
):

    result = evaluate_extreme_line(
        dataset,
        slope,
        intercept,
        line_type
    )

    correct = result.close_to_extreme

    if correct:

        feedback = "correct_extreme_gradient"

    elif not result.acceptable:

        feedback = "review_uncertainty_rectangles"

    else:

        feedback = "gradient_not_extreme_enough"

    return AssessmentResult(
        skill_id="GA.06",
        correct=correct,
        score=1.0 if correct else 0.0,
        feedback_code=feedback
    )


def assess_gradient_uncertainty(
    submitted,
    minimum_gradient,
    maximum_gradient
):

    if maximum_gradient < minimum_gradient:

        raise ValueError(
            "Invalid gradient interval."
        )

    expected = (
        maximum_gradient - minimum_gradient
    ) / 2

    return assess_numeric_answer(
        skill_id="GA.07",
        submitted=submitted,
        expected=expected
    )


def summarize_assessment(results):

    results = list(results)

    total = len(results)

    correct = sum(
        result.correct
        for result in results
    )

    return {
        "total": total,
        "correct": correct,
        "percentage": (
            100 * correct / total
            if total
            else None
        ),
        "skills": [
            result.to_dict()
            for result in results
        ]
    }
