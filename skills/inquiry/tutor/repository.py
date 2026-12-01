import streamlit as st

from auth import get_authenticated_client


TABLE = "inquiry_tutor_events"


def save_tutor_event(event):

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise RuntimeError("Authentication required")

    client = get_authenticated_client()

    row = {
        "user_id": str(user_id),
        "session_id": str(event["session_id"]),
        "skill_id": event["skill_id"],
        "instance_id": str(event["instance_id"]),
        "learning_mode": event["learning_mode"],
        "assistance_type": event["assistance_type"],
        "request_number": event["request_number"],
        "draft_present": event["draft_present"],
        "response_time_ms": event["response_time_ms"],
        "ui_language": event["ui_language"],
        "ai_language": event["ai_language"],
        "model": event["model"],

        "tutor_version": event["tutor_version"],
        "support_level": event.get("support_level"),
        "support_reason": event.get("support_reason"),
        "adaptive_version": event.get("adaptive_version")
    }

    result = (
        client.table(TABLE)
        .insert(row)
        .execute()
    )

    if not result.data:
        raise RuntimeError("Tutor event was not saved")

    return result.data[0]


def get_tutor_events(skill_id=None):

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise RuntimeError("Authentication required")

    client = get_authenticated_client()

    rows = []
    offset = 0
    page_size = 500

    while True:

        query = (
            client.table(TABLE)
            .select("*")
            .eq("user_id", str(user_id))
        )

        if skill_id:
            query = query.eq("skill_id", skill_id)

        result = (
            query
            .order("created_at")
            .order("id")
            .range(
                offset,
                offset + page_size - 1
            )
            .execute()
        )

        batch = result.data or []

        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows
