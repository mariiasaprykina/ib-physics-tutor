ASSESSMENT_REGISTRY = {

    "I1.08": {
        "title": "Designing experimental procedures",
        "assessment_type": "procedure",
        "rubric": "procedure.json",
        "context_type": "scenario",
        "experiments": ["LEN-RULER-01"]
    },


    "I1.01": {
        "title": "Formulating research questions",
        "assessment_type": "research_question",
        "rubric": "research_question.json",
        "context_type": "scenario",
        "experiments": ["LEN-RULER-01"]
    },

    "I1.03": {
        "title": "Hypothesis formulation",
        "assessment_type": "hypothesis",
        "rubric": "hypothesis.json",
        "context_type": "model",
        "experiments": ["LEN-RULER-01"]
    }

}


def get_assessment_definition(skill_id):

    if skill_id not in ASSESSMENT_REGISTRY:
        raise ValueError(
            f"Unsupported assessment skill: {skill_id}"
        )

    return ASSESSMENT_REGISTRY[skill_id]
