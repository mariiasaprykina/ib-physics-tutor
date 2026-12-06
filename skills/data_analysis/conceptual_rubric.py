RUBRIC_VERSION = "1.0"

CONCEPTUAL_RUBRIC = {
    "GA.08": {
        "title": "Physical interpretation",
        "criteria": {
            "physical_model": (
                "Correct physical relationship "
                "between the investigated variables."
            ),
            "gradient_meaning": (
                "Correct interpretation of the gradient "
                "for the selected axis transformations."
            ),
            "physical_quantity": (
                "Correct connection between the gradient "
                "and the relevant physical quantity."
            )
        }
    },
    "GA.10": {
        "title": "Scientific conclusion",
        "criteria": {
            "relationship": (
                "Scientifically correct conclusion "
                "about the investigated relationship."
            ),
            "experimental_evidence": (
                "Conclusion supported by the actual "
                "experimental data and graph."
            ),
            "uncertainty": (
                "Appropriate consideration of "
                "measurement uncertainties and limitations."
            )
        }
    }
}

SCORE_DESCRIPTORS = {
    0: "Not demonstrated",
    1: "Partially demonstrated",
    2: "Fully demonstrated"
}
