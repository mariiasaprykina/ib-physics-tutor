from skills.translations import skill_text


PLANNING_LABELS = {
    "research_question": "Research question",
    "hypothesis": "Hypothesis",
    "independent_variable": "Independent variable",
    "dependent_variable": "Dependent variable",
    "controlled_variables": "Controlled variables",
    "methodology": "Experimental methodology",
    "uncertainties": "Measurement uncertainties",
}


EVALUATION_LABELS = {
    "relationship": "Experimental relationship",
    "hypothesis": "Evaluation of hypothesis",
    "physical_interpretation": "Physical interpretation",
    "uncertainty": "Uncertainty analysis",
    "reference_comparison": "Comparison with reference value",
    "limitations": "Experimental limitations",
    "improvements": "Proposed improvements",
    "conclusion": "Scientific conclusion",
}


def planning_label(field_id):

    return skill_text(
        PLANNING_LABELS.get(
            field_id,
            field_id.replace("_", " ").capitalize()
        )
    )


def evaluation_label(field_id):

    return skill_text(
        EVALUATION_LABELS.get(
            field_id,
            field_id.replace("_", " ").capitalize()
        )
    )


def localized_dataframe(frame):

    return frame.rename(
        columns=lambda column: skill_text(str(column))
    )
