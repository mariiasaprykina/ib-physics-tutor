INTERPRETATIONS = {
    "LIN-A01": {
        ("Square", "Original"): {
            "gradient": "m/r",
            "x_unit": "m²/s²",
            "y_unit": "N",
            "gradient_unit": "kg/m"
        },
        ("Original", "Square root"): {
            "gradient": "sqrt(m/r)",
            "x_unit": "m/s",
            "y_unit": "N^0.5",
            "gradient_unit": "(kg/m)^0.5"
        }
    },

    "LIN-A02": {
        ("Inverse square", "Original"): {
            "gradient": "4rhoL/pi",
            "x_unit": "m^-2",
            "y_unit": "ohm",
            "gradient_unit": "ohm m²"
        },
        ("Square", "Reciprocal"): {
            "gradient": "pi/(4rhoL)",
            "x_unit": "m²",
            "y_unit": "ohm^-1",
            "gradient_unit": "ohm^-1 m^-2"
        }
    },

    "LIN-A03": {
        ("Original", "Natural logarithm"): {
            "gradient": "-lambda",
            "x_unit": "s",
            "y_unit": "dimensionless",
            "gradient_unit": "s^-1"
        }
    }
}


def get_interpretation(task, pair):

    return INTERPRETATIONS[
        task["id"]
    ][tuple(pair)]


def evaluate_units(task, pair, x_unit, y_unit):

    expected = get_interpretation(task, pair)

    return (
        int(x_unit == expected["x_unit"])
        + int(y_unit == expected["y_unit"])
    )


def evaluate_gradient(task, pair, answer):

    expected = get_interpretation(task, pair)

    return 2 if answer == expected["gradient"] else 0


def get_expected_intercept(task):

    if task["id"] in ("LIN-A01", "LIN-A02"):

        return "zero_theoretical_intercept"

    if task["id"] == "LIN-A03":

        return "log_initial_activity"

    raise ValueError("Unknown assessment task")


def evaluate_intercept(task, answer):

    expected = get_expected_intercept(task)

    return 2 if answer == expected else 0


def get_expected_intercept(task):

    if task["id"] in ("LIN-A01", "LIN-A02"):

        return "zero_theoretical_intercept"

    if task["id"] == "LIN-A03":

        return "log_initial_activity"

    raise ValueError("Unknown assessment task")


def evaluate_intercept(task, answer):

    expected = get_expected_intercept(task)

    return 2 if answer == expected else 0
