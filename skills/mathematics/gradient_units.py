GRADIENT_UNITS = {

    ("LIN-P01", "Square", "Original"):
        r"\mathrm{m\,s^{-2}}",

    ("LIN-P01", "Original", "Square root"):
        r"\mathrm{m^{1/2}\,s^{-1}}",

    ("LIN-P02", "Original", "Square"):
        r"\mathrm{s^2\,m^{-1}}",

    ("LIN-P02", "Square root", "Original"):
        r"\mathrm{s\,m^{-1/2}}",

    ("LIN-P03", "Reciprocal", "Original"):
        r"\mathrm{Pa\,m^3}",

    ("LIN-P03", "Original", "Reciprocal"):
        r"\mathrm{Pa^{-1}\,m^{-3}}",

    ("LIN-P04", "Original", "Natural logarithm"):
        r"\mathrm{s^{-1}}",
}


UNIT_OPTIONS = [

    r"\mathrm{m\,s^{-2}}",
    r"\mathrm{m\,s^{-1}}",
    r"\mathrm{m^{1/2}\,s^{-1}}",
    r"\mathrm{s^2\,m^{-1}}",
    r"\mathrm{s\,m^{-1/2}}",
    r"\mathrm{Pa\,m^3}",
    r"\mathrm{Pa^{-1}\,m^{-3}}",
    r"\mathrm{Pa\,m^{-3}}",
    r"\mathrm{s^{-1}}",
    r"\mathrm{s}",
    r"\mathrm{m^{-1}}",
    r"\mathrm{dimensionless}",
]


def get_gradient_unit(task_id, pair):

    key = (task_id, *pair)

    if key not in GRADIENT_UNITS:
        raise ValueError(
            f"Unsupported transformation: {key}"
        )

    return GRADIENT_UNITS[key]


def evaluate_gradient_unit(task_id, pair, answer):

    return answer == get_gradient_unit(
        task_id, pair
    )
