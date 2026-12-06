from .conceptual_rubric import CONCEPTUAL_RUBRIC


def build_conceptual_schema():

    criterion_schema = {
        "type": "object",
        "properties": {
            "score": {
                "type": "integer",
                "enum": [0, 1, 2]
            },
            "evidence": {
                "type": "string"
            },
            "feedback": {
                "type": "string"
            },
            "guiding_question": {
                "type": "string"
            }
        },
        "required": [
            "score",
            "evidence",
            "feedback",
            "guiding_question"
        ],
        "additionalProperties": False
    }

    skills = {}

    for skill_id, skill in CONCEPTUAL_RUBRIC.items():

        criteria = {
            criterion_id: criterion_schema
            for criterion_id in skill["criteria"]
        }

        skills[skill_id] = {
            "type": "object",
            "properties": criteria,
            "required": list(criteria),
            "additionalProperties": False
        }

    return {
        "type": "object",
        "properties": skills,
        "required": list(skills),
        "additionalProperties": False
    }
