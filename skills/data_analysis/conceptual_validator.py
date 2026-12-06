import json

from .conceptual_rubric import (
    CONCEPTUAL_RUBRIC,
    RUBRIC_VERSION
)


ANSWER_FIELDS = {
    "GA.08": "interpretation",
    "GA.10": "conclusion"
}


def validate_conceptual_assessment(
    raw_response,
    answers
):

    response = json.loads(raw_response)

    if not isinstance(response, dict):
        raise ValueError("Invalid assessment response.")

    if set(response) != set(CONCEPTUAL_RUBRIC):
        raise ValueError("Unexpected assessment skills.")

    results = []

    for skill_id, skill in CONCEPTUAL_RUBRIC.items():

        answer = str(
            answers.get(ANSWER_FIELDS[skill_id]) or ""
        )

        expected = set(skill["criteria"])
        submitted = response[skill_id]

        if not isinstance(submitted, dict):
            raise ValueError("Invalid criterion structure.")

        if set(submitted) != expected:
            raise ValueError("Invalid assessment criteria.")

        criteria = []

        for criterion_id in skill["criteria"]:

            item = submitted[criterion_id]

            score = item["score"]
            evidence = item["evidence"].strip()

            if type(score) is not int or score not in (0, 1, 2):
                raise ValueError("Invalid criterion score.")

            if not answer.strip():

                score = 0
                evidence = ""

            elif evidence and evidence not in answer:

                raise ValueError(
                    "AI evidence does not match "
                    "the submitted answer."
                )

            elif score > 0 and not evidence:

                raise ValueError(
                    "Positive score without evidence."
                )

            criteria.append({
                "criterion_id": criterion_id,
                "score": score,
                "maximum_score": 2,
                "evidence": evidence,
                "feedback": item["feedback"],
                "guiding_question":
                    item["guiding_question"]
            })

        total = sum(
            item["score"]
            for item in criteria
        )

        maximum = 2 * len(criteria)

        results.append({

            "skill_id": skill_id,

            "score": total,

            "maximum_score": maximum,

            "percentage": 100 * total / maximum,

            "criteria": criteria,

            "rubric_version": RUBRIC_VERSION,

            "assessment_method": "ai_rubric"
        })

    return results
