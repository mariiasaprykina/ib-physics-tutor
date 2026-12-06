import re
import unicodedata


def normalize_unit(value):

    value = unicodedata.normalize(
        "NFKC", str(value)
    )

    value = (
        value
        .replace("−", "-")
        .replace("·", "*")
        .replace("⋅", "*")
        .replace("×", "*")
        .replace("**", "^")
        .replace("√m", "m^0.5")
    )

    return re.sub(r"\s+", "", value)


UNIT_OPTIONS = {

    ("identity", "square"): {
        "s^2/m",
        "s2/m",
        "s^2*m^-1",
        "s2*m-1",
        "s^2m^-1",
        "s2m-1"
    },

    ("sqrt", "identity"): {
        "s/m^0.5",
        "s/m^(1/2)",
        "s*m^-0.5",
        "sm^-0.5",
        "s*m^(-1/2)",
        "s/m^(0.5)"
    }
}


def assess_pendulum_units(
    x_transform,
    y_transform,
    answer
):

    pair = (
        x_transform,
        y_transform
    )

    accepted = UNIT_OPTIONS.get(pair)

    if accepted is None:

        return {
            "skill_id": "GA.09",
            "correct": None,
            "score": None,
            "feedback_code":
                "unsupported_transformation_for_units"
        }

    correct = (
        normalize_unit(answer)
        in accepted
    )

    return {
        "skill_id": "GA.09",
        "correct": correct,
        "score": int(correct),
        "feedback_code": (
            "correct_gradient_units"
            if correct
            else "review_gradient_units"
        )
    }
