import math

from skills.mathematics.assessment.bank import (
    build_assessment_dataset,
)

from skills.data_analysis.transformations import (
    Transformation,
    transform_dataset,
)

from skills.data_analysis.regression import (
    linear_regression,
)


RUBRIC_VERSION = "1.0"

TRANSFORMS = {
    "Original": Transformation.IDENTITY,
    "Square": Transformation.SQUARE,
    "Square root": Transformation.SQRT,
    "Reciprocal": Transformation.RECIPROCAL,
    "Inverse square": Transformation.INVERSE_SQUARE,
    "Natural logarithm": Transformation.LN,
}


def evaluate_variables(task, independent, dependent):

    return (
        int(independent == task["independent"])
        + int(dependent == task["dependent"])
    )


def evaluate_controlled(task, selected):

    expected = set(task["controlled"])
    selected = set(selected)

    if selected == expected:
        return 2

    if selected and selected < expected:
        return 1

    return 0


def evaluate_transformation(task, pair):

    return 2 if list(pair) in task["accepted_pairs"] else 0


def get_reference_fit(task, pair):

    if list(pair) not in task["accepted_pairs"]:
        raise ValueError("Unsupported transformation")

    dataset = build_assessment_dataset(task)

    transformed = transform_dataset(
        dataset,
        TRANSFORMS[pair[0]],
        TRANSFORMS[pair[1]],
    )

    return linear_regression(transformed)


def calculate_expected_parameter(task, pair):

    fit = get_reference_fit(task, pair)
    gradient = fit.slope

    preferred = (
        list(pair) == task["preferred_pair"]
    )

    if task["id"] == "LIN-A01":

        radius = task["radius"]

        if preferred:
            return radius * gradient

        return radius * gradient**2

    if task["id"] == "LIN-A02":

        length = task["length"]

        if preferred:
            return math.pi * gradient / (4 * length)

        return math.pi / (4 * length * gradient)

    if task["id"] == "LIN-A03":

        return -math.log(2) / gradient

    raise ValueError("Unknown assessment task")


def evaluate_calculation(task, pair, answer):

    try:

        expected = calculate_expected_parameter(
            task, pair
        )

        answer = float(answer)

    except (ValueError, TypeError, ZeroDivisionError):

        return 0

    if not math.isfinite(answer):
        return 0

    if math.isclose(
        answer,
        expected,
        rel_tol=0.03,
        abs_tol=0.0,
    ):
        return 3

    return 0


def evaluate_assessment(task, answers):

    from skills.mathematics.assessment.interpretation import (
        evaluate_units,
        evaluate_gradient,
        evaluate_intercept,
    )

    pair = answers.get("pair", [])

    transformation_score = evaluate_transformation(
        task, pair
    )

    scores = {
        "variables": evaluate_variables(
            task,
            answers.get("independent"),
            answers.get("dependent"),
        ),

        "controlled": evaluate_controlled(
            task,
            answers.get("controlled", []),
        ),

        "transformation": transformation_score,

        "units": 0,

        "gradient": 0,

        "calculation": 0,

        "intercept": evaluate_intercept(
            task,
            answers.get("intercept"),
        ),
    }

    pair = task["preferred_pair"]

    if pair:

        scores["units"] = evaluate_units(
            task,
            pair,
            answers.get("x_unit"),
            answers.get("y_unit"),
        )

        scores["gradient"] = evaluate_gradient(
            task,
            pair,
            answers.get("gradient"),
        )

        scores["calculation"] = evaluate_calculation(
            task,
            pair,
            answers.get("calculation"),
        )

    maximum = {
        "variables": 2,
        "controlled": 2,
        "transformation": 2,
        "units": 2,
        "gradient": 2,
        "calculation": 3,
        "intercept": 2,
    }

    total = sum(scores.values())

    return {
        "task_id": task["id"],
        "rubric_version": RUBRIC_VERSION,
        "scores": scores,
        "maximum": maximum,
        "total": total,
        "max_score": 15,
        "percentage": round(total / 15 * 100, 1),
    }
