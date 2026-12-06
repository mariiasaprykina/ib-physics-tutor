from .transformations import Transformation as T


SCENARIOS = {

    "Simple pendulum": {

        "research_question": (
            "How does the length of a pendulum "
            "affect its period?"
        ),

        "model": r"T=2\pi\sqrt{\frac{L}{g}}",

        "linear_model": (
            r"T^2=\frac{4\pi^2}{g}L"
        ),

        "accepted_pairs": [
            (T.IDENTITY, T.SQUARE),
            (T.SQRT, T.IDENTITY)
        ],

        "preferred_pair": (
            T.IDENTITY,
            T.SQUARE
        ),

        "gradient_meaning": (
            r"k=\frac{4\pi^2}{g}"
        ),

        "gradient_unit": "s²/m",

        "physical_quantity": (
            "Gravitational acceleration"
        )
    },

    "Hooke's law": {

        "research_question": (
            "How does the applied force "
            "depend on spring extension?"
        ),

        "model": r"F=kx",

        "linear_model": r"F=kx",

        "accepted_pairs": [
            (T.IDENTITY, T.IDENTITY)
        ],

        "preferred_pair": (
            T.IDENTITY,
            T.IDENTITY
        ),

        "gradient_meaning": (
            r"k=\frac{\Delta F}{\Delta x}"
        ),

        "gradient_unit": "N/m",

        "physical_quantity": "Spring constant"
    },

    "Uniform acceleration": {

        "research_question": (
            "How does displacement depend "
            "on time for motion from rest "
            "with constant acceleration?"
        ),

        "model": r"s=\frac{1}{2}at^2",

        "linear_model": r"s=\frac{a}{2}t^2",

        "accepted_pairs": [
            (T.SQUARE, T.IDENTITY),
            (T.IDENTITY, T.SQRT)
        ],

        "preferred_pair": (
            T.SQUARE,
            T.IDENTITY
        ),

        "gradient_meaning": r"k=\frac{a}{2}",

        "gradient_unit": "m/s²",

        "physical_quantity": "Acceleration"
    },

    "Boyle's law": {

        "research_question": (
            "How does gas pressure depend "
            "on volume at constant temperature?"
        ),

        "model": r"pV=C",

        "linear_model": r"p=C\frac{1}{V}",

        "accepted_pairs": [
            (T.RECIPROCAL, T.IDENTITY),
            (T.IDENTITY, T.RECIPROCAL)
        ],

        "preferred_pair": (
            T.RECIPROCAL,
            T.IDENTITY
        ),

        "gradient_meaning": r"k=pV",

        "gradient_unit": "kPa·cm³",

        "physical_quantity": (
            "Pressure-volume constant"
        )
    },

    "Inverse square law": {

        "research_question": (
            "How does intensity depend "
            "on distance from a point source?"
        ),

        "model": r"I=\frac{C}{r^2}",

        "linear_model": r"I=C\frac{1}{r^2}",

        "accepted_pairs": [
            (T.INVERSE_SQUARE, T.IDENTITY),
            (T.IDENTITY, T.RECIPROCAL)
        ],

        "preferred_pair": (
            T.INVERSE_SQUARE,
            T.IDENTITY
        ),

        "gradient_meaning": r"k=C",

        "gradient_unit": "W",

        "physical_quantity": (
            "Intensity-distance constant"
        )
    },

    "Capacitor discharge": {

        "research_question": (
            "How does capacitor voltage "
            "change during discharge?"
        ),

        "model": r"U=U_0e^{-t/(RC)}",

        "linear_model": (
            r"\ln(U/U_{\mathrm{ref}})"
            r"=\ln(U_0/U_{\mathrm{ref}})"
            r"-\frac{t}{RC}"
        ),

        "accepted_pairs": [
            (T.IDENTITY, T.LN),
            (T.IDENTITY, T.LOG10)
        ],

        "preferred_pair": (
            T.IDENTITY,
            T.LN
        ),

        "gradient_meaning": (
            r"k=-\frac{1}{RC}"
        ),

        "gradient_unit": "s⁻¹",

        "physical_quantity": "Time constant"
    }
}


# For inverse square law, both axes must be
# transformed when using reciprocal intensity.

SCENARIOS["Inverse square law"][
    "accepted_pairs"
] = [
    (T.INVERSE_SQUARE, T.IDENTITY),
    (T.SQUARE, T.RECIPROCAL)
]


def get_scenario(name):

    return SCENARIOS.get(name)
