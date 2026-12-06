from .units_assessment import assess_pendulum_units
import math

from .assessment import (
    assess_linearization,
    assess_best_fit,
    assess_extreme_gradient
)


def make_result(skill_id, correct, feedback):

    return {
        "skill_id": skill_id,
        "correct": correct,
        "score": (
            int(correct)
            if correct is not None
            else None
        ),
        "feedback_code": feedback
    }


def numeric_matches(answer, expected):

    if answer is None:
        return False

    return math.isclose(
        float(answer),
        float(expected),
        rel_tol=0.02,
        abs_tol=1e-8
    )


def evaluate_graph_submission(
    task,
    dataset,
    x_transform,
    y_transform,
    answers,
    lines
):

    results = []

    variables_correct = (
        answers.get("independent_variable")
        == task["variables"]["independent"]
        and
        answers.get("dependent_variable")
        == task["variables"]["dependent"]
    )

    results.append(
        make_result(
            "GA.01",
            variables_correct,
            "variables_identification"
        )
    )

    results.append(
        assess_linearization(
            x_transform,
            y_transform,
            task["accepted_transformations"]
        ).to_dict()
    )

    best = lines["best"]
    maximum = lines["maximum"]
    minimum = lines["minimum"]

    results.append(
        assess_best_fit(
            dataset,
            best["gradient"],
            best["intercept"]
        ).to_dict()
    )

    results.append(
        make_result(
            "GA.04",
            numeric_matches(
                answers.get("gradient"),
                best["gradient"]
            ),
            "gradient_calculation"
        )
    )

    results.append(
        make_result(
            "GA.05",
            numeric_matches(
                answers.get("intercept"),
                best["intercept"]
            ),
            "intercept_calculation"
        )
    )

    maximum_result = assess_extreme_gradient(
        dataset,
        maximum["gradient"],
        maximum["intercept"],
        "maximum"
    )

    minimum_result = assess_extreme_gradient(
        dataset,
        minimum["gradient"],
        minimum["intercept"],
        "minimum"
    )

    ordered = (
        minimum["gradient"]
        <= best["gradient"]
        <= maximum["gradient"]
    )

    results.append(
        make_result(
            "GA.06",
            maximum_result.correct
            and minimum_result.correct
            and ordered,
            "extreme_gradient_lines"
        )
    )

    expected_uncertainty = (
        maximum["gradient"]
        - minimum["gradient"]
    ) / 2

    results.append(
        make_result(
            "GA.07",
            ordered and numeric_matches(
                answers.get("gradient_uncertainty"),
                expected_uncertainty
            ),
            "gradient_uncertainty_calculation"
        )
    )

    results.append(
        make_result(
            "GA.08",
            None,
            "awaiting_rubric_evaluation"
        )
    )

    results.append(
        assess_pendulum_units(
            x_transform.value,
            y_transform.value,
            answers.get("units", "")
        )
    )

    results.append(
        make_result(
            "GA.10",
            None,
            "awaiting_rubric_evaluation"
        )
    )

    return results
