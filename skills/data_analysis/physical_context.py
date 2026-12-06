PHYSICAL_CONTEXTS = {

    "GA-PENDULUM-01": {

        "model": "T = 2*pi*sqrt(L/g)",

        "assumptions": [
            "Small initial angle",
            "Negligible air resistance",
            "Constant gravitational acceleration",
            "Approximately ideal simple pendulum"
        ],

        "linearizations": [

            {
                "x": "identity",
                "y": "square",
                "equation": "T^2 = (4*pi^2/g)*L",
                "gradient": "4*pi^2/g",
                "gradient_unit": "s^2/m",
                "physical_quantity": "g = 4*pi^2/k"
            },

            {
                "x": "sqrt",
                "y": "identity",
                "equation": "T = (2*pi/sqrt(g))*sqrt(L)",
                "gradient": "2*pi/sqrt(g)",
                "gradient_unit": "s/m^0.5",
                "physical_quantity": "g = 4*pi^2/k^2"
            }
        ],

        "expected_relationship": (
            "The period is proportional to "
            "the square root of the pendulum length."
        ),

        "evaluation_principles": [
            "Use the submitted experimental values.",
            "Consider gradient uncertainty.",
            "Distinguish agreement from proof.",
            "Consider the assumptions of the model."
        ]
    }
}


def get_physical_context(scenario_id):

    if scenario_id not in PHYSICAL_CONTEXTS:
        raise ValueError("Unknown physical context.")

    return PHYSICAL_CONTEXTS[scenario_id]
