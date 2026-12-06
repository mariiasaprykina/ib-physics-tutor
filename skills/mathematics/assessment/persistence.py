import json

from skills.progress.weighted_assessment import (
    start_weighted_assessment,
    save_weighted_answer,
    complete_weighted_assessment,
)

from skills.progress.scoring import validate_score

from skills.mathematics.assessment.competencies import (
    ASSESSMENT_COMPETENCIES,
    get_assessment_maximum,
)

from skills.mathematics.assessment.evaluator import (
    RUBRIC_VERSION,
)

SKILL_ID = "T3.27"
CONTENT_VERSION = "1.0"


def start_linearisation_session(task, level):

    return start_weighted_assessment(
        skill_id=SKILL_ID,
        task_id=task["id"],
        physics_level=level,
        question_count=len(ASSESSMENT_COMPETENCIES),
        rubric_version=RUBRIC_VERSION,
        content_version=CONTENT_VERSION
    )


def extract_competency_answer(answers, competency):

    if competency == "variables":
        return {
            "independent": answers.get("independent"),
            "dependent": answers.get("dependent")
        }

    if competency == "units":
        return {
            "x_unit": answers.get("x_unit"),
            "y_unit": answers.get("y_unit")
        }

    if competency == "transformation":
        return answers.get("pair")

    return answers.get(competency)


def build_assessment_records(task, answers, result):

    records = []

    for key, competency in ASSESSMENT_COMPETENCIES.items():

        awarded, maximum = validate_score(
            result["scores"][key],
            result["maximum"][key]
        )

        if maximum != competency["maximum"]:
            raise ValueError(
                f"Rubric mismatch: {key}"
            )

        answer = extract_competency_answer(
            answers, key
        )

        records.append({
            "question_id": (
                f"{task['id']}:{competency['id']}"
            ),
            "competency_id": competency["id"],
            "selected_answer": json.dumps(
                answer,
                ensure_ascii=False
            ),
            "score_awarded": awarded,
            "score_maximum": maximum
        })

    total = sum(
        row["score_awarded"]
        for row in records
    )

    maximum = sum(
        row["score_maximum"]
        for row in records
    )

    if total != result["total"]:
        raise ValueError("Total score mismatch")

    if maximum != get_assessment_maximum():
        raise ValueError("Maximum score mismatch")

    return records


def save_linearisation_result(
    session_id,
    task,
    answers,
    result,
    duration_ms=None
):

    records = build_assessment_records(
        task, answers, result
    )

    for record in records:

        save_weighted_answer(
            session_id=session_id,
            skill_id=SKILL_ID,
            rubric_version=RUBRIC_VERSION,
            content_version=CONTENT_VERSION,
            **record
        )

    complete_weighted_assessment(
        session_id=session_id,
        total_score=result["total"],
        maximum_score=result["max_score"],
        duration_ms=duration_ms
    )

    return session_id
