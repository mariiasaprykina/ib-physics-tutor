from uuid import uuid4

import streamlit as st

from auth import get_authenticated_client


def get_learning_session_id():

    key = "skill_learning_session_id"

    if key not in st.session_state:
        st.session_state[key] = str(uuid4())

    return st.session_state[key]


def save_skill_attempt(
    skill_id,
    competency_id,
    activity_type,
    question_id,
    attempt_number,
    is_correct,
    hint_used=False,
    selected_answer=None,
    response_time_ms=None,
    content_version="1.0",
    session_id=None
):

    client = get_authenticated_client()

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise RuntimeError("Student is not authenticated.")

    row = {
        "user_id": str(user_id),
        "session_id": session_id or get_learning_session_id(),
        "skill_id": skill_id,
        "competency_id": competency_id,
        "activity_type": activity_type,
        "question_id": question_id,
        "attempt_number": attempt_number,
        "is_correct": bool(is_correct),
        "hint_used": bool(hint_used),
        "selected_answer": selected_answer,
        "response_time_ms": response_time_ms,
        "content_version": content_version
    }

    result = (
        client.table("skill_attempts")
        .upsert(
            row,
            on_conflict=(
                "user_id,session_id,skill_id,"
                "activity_type,question_id,"
                "attempt_number"
            ),
            ignore_duplicates=True
        )
        .execute()
    )

    return result.data


def get_skill_attempts(skill_id=None):

    client = get_authenticated_client()

    query = (
        client.table("skill_attempts")
        .select("*")
        .order("created_at", desc=True)
    )

    if skill_id:
        query = query.eq("skill_id", skill_id)

    rows = []
    offset = 0
    page_size = 500

    while True:

        result = query.range(
            offset,
            offset + page_size - 1
        ).execute()

        batch = result.data or []

        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows


def start_skill_assessment(
    skill_id,
    question_count,
    content_version="1.0"
):

    client = get_authenticated_client()
    user_id = st.session_state["user_id"]

    session_id = str(uuid4())

    client.table(
        "skill_assessment_sessions"
    ).insert({
        "id": session_id,
        "user_id": str(user_id),
        "skill_id": skill_id,
        "question_count": question_count,
        "content_version": content_version,
        "status": "in_progress"
    }).execute()

    return session_id


def save_assessment_answer(
    session_id,
    skill_id,
    question,
    selected,
    content_version="1.0"
):

    client = get_authenticated_client()

    row = {
        "user_id": str(
            st.session_state["user_id"]
        ),
        "session_id": session_id,
        "skill_id": skill_id,
        "competency_id": question["competency"],
        "activity_type": "assessment",
        "question_id": question["id"],
        "attempt_number": 1,
        "is_correct": selected == question["correct"],
        "hint_used": False,
        "selected_answer": selected,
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



def complete_skill_assessment(
    session_id,
    finished_early=False
):

    from datetime import datetime, timezone

    client = get_authenticated_client()

    status = (
        "finished_early"
        if finished_early
        else "completed"
    )

    result = client.table(
        "skill_assessment_sessions"
    ).update({
        "status": status,
        "completed_at": datetime.now(
            timezone.utc
        ).isoformat()
    }).eq(
        "id", session_id
    ).eq(
        "status", "in_progress"
    ).execute()

    if not result.data:

        existing = client.table(
            "skill_assessment_sessions"
        ).select("status").eq(
            "id", session_id
        ).execute().data

        if not existing or existing[0]["status"] != status:

            raise RuntimeError(
                "Assessment could not be finalised."
            )


def get_assessment_sessions(skill_id=None):

    client = get_authenticated_client()

    query = client.table(
        "skill_assessment_sessions"
    ).select("*").order("created_at")

    if skill_id:
        query = query.eq("skill_id", skill_id)

    rows = []
    offset = 0

    while True:

        batch = query.range(
            offset, offset + 499
        ).execute().data or []

        rows.extend(batch)

        if len(batch) < 500:
            break

        offset += 500

    return rows
