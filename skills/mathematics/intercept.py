INTERCEPT_QUESTIONS = {

    "LIN-P01": {
        "question": (
            "What is the expected vertical intercept "
            "for the theoretical model of motion from rest "
            "with zero initial displacement?"
        ),
        "options": [
            "Zero",
            "Initial velocity",
            "Acceleration",
            "Final displacement"
        ],
        "correct": 0,
        "explanation": (
            "The theoretical linearised model "
            "predicts a zero intercept."
        )
    },

    "LIN-P02": {
        "question": (
            "What vertical intercept is predicted "
            "by the idealised pendulum model?"
        ),
        "options": [
            "Gravitational acceleration",
            "Initial angular amplitude",
            "Zero",
            "Mass of the pendulum"
        ],
        "correct": 2,
        "explanation": (
            "The mathematical model predicts "
            "a zero intercept. This is an extrapolation "
            "of the idealised relationship."
        )
    },

    "LIN-P03": {
        "question": (
            "What vertical intercept is predicted "
            "by the linearised ideal gas model?"
        ),
        "options": [
            "Absolute temperature",
            "Zero",
            "Amount of gas",
            "Atmospheric pressure"
        ],
        "correct": 1,
        "explanation": (
            "For constant temperature and amount "
            "of gas, the linearised relationship "
            "has a theoretical zero intercept."
        )
    },

    "LIN-P04": {
        "question": (
            r"What does the intercept of "
            r"$\ln(U/U_{\mathrm{ref}})$ against time "
            r"represent?"
        ),
        "options": [
            r"$RC$",
            r"$-\frac{1}{RC}$",
            r"$U_0$",
            r"$\ln(U_0/U_{\mathrm{ref}})$"
        ],
        "correct": 3,
        "explanation": (
            r"The intercept is "
            r"$c=\ln(U_0/U_{\mathrm{ref}})$."
        )
    }
}


def get_intercept_question(task_id):

    return INTERCEPT_QUESTIONS[task_id]


def evaluate_intercept(task_id, answer):

    question = get_intercept_question(task_id)

    return answer == question["correct"]
