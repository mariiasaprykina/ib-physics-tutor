import streamlit as st

from skills.progress.repository import (
    get_authenticated_client,
    start_skill_assessment,
    complete_skill_assessment,
)

from skills.progress.scoring import validate_score


def start_weighted_assessment(
    skill_id,
    task_id,
    physics_level,
    question_count,
    rubric_version="1.0",
    content_version="1.0"
):

    if physics_level not in ("SL", "HL"):
        raise ValueError("Invalid physics level")

    session_id = start_skill_assessment(
        skill_id=skill_id,
        question_count=question_count,
        content_version=content_version
    )

    client = get_authenticated_client()

    client.table(
        "skill_assessment_sessions"
    ).update({
        "task_id": task_id,
        "physics_level": physics_level,
        "rubric_version": rubric_version
    }).eq(
        "id", session_id
    ).eq(
        "user_id", str(st.session_state["user_id"])
    ).execute()

    return session_id


def save_weighted_answer(
    session_id,
    skill_id,
    question_id,
    competency_id,
    selected_answer,
    score_awarded,
    score_maximum,
    rubric_version="1.0",
    content_version="1.0"
):

    awarded, maximum = validate_score(
        score_awarded,
        score_maximum
    )

    client = get_authenticated_client()

    row = {
        "user_id": str(st.session_state["user_id"]),
        "session_id": session_id,
        "skill_id": skill_id,
        "competency_id": competency_id,
        "activity_type": "assessment",
        "question_id": question_id,
        "attempt_number": 1,
        "is_correct": awarded == maximum,
        "hint_used": False,
        "selected_answer": selected_answer,
        "score_awarded": awarded,
        "score_maximum": maximum,
        "rubric_version": rubric_version,
        "content_version": content_version
    }

    client.table("skill_attempts").upsert(
        row,
        on_conflict=(
            "user_id,session_id,skill_id,"
            "activity_type,question_id,"
            "attempt_number"
        ),
        ignore_duplicates=True
    ).execute()


def complete_weighted_assessment(
    session_id,
    total_score,
    maximum_score,
    duration_ms=None
):

    total, maximum = validate_score(
        total_score,
        maximum_score
    )

    client = get_authenticated_client()

    payload = {
        "total_score": total,
        "maximum_score": maximum
    }

    if duration_ms is not None:

        if duration_ms < 0:
            raise ValueError("Invalid assessment duration")

        payload["duration_ms"] = int(duration_ms)

    client.table(
        "skill_assessment_sessions"
    ).update(
        payload
    ).eq(
        "id", session_id
    ).eq(
        "user_id", str(st.session_state["user_id"])
    ).eq(
        "status", "in_progress"
    ).execute()

    complete_skill_assessment(session_id)
