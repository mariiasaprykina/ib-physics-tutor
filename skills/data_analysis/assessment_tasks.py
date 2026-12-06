from .transformations import Transformation


PENDULUM_ASSESSMENT = {

    "scenario_id": "GA-PENDULUM-01",

    "title": "Simple Pendulum: Graph Analysis",

    "dataset_name": "Simple pendulum",

    "research_question": (
        "How does the length of a simple "
        "pendulum affect its period?"
    ),

    "variables": {
        "options": [
            "Pendulum length",
            "Period of oscillation",
            "Bob mass",
            "Initial angle"
        ],
        "independent": "Pendulum length",
        "dependent": "Period of oscillation"
    },

    "accepted_transformations": [
        (
            Transformation.IDENTITY,
            Transformation.SQUARE
        ),
        (
            Transformation.SQRT,
            Transformation.IDENTITY
        )
    ],

    "interpretation_question": (
        "What physical information can be obtained "
        "from the gradient of your linearized graph?"
    ),

    "conclusion_question": (
        "Describe the relationship between pendulum "
        "length and period. Support your conclusion "
        "using your experimental results and "
        "measurement uncertainties."
    )
}


ASSESSMENT_TASKS = {
    "GA-PENDULUM-01": PENDULUM_ASSESSMENT
}


def get_assessment_task(scenario_id):

    if scenario_id not in ASSESSMENT_TASKS:
        raise ValueError("Unknown assessment scenario.")

    return ASSESSMENT_TASKS[scenario_id]
