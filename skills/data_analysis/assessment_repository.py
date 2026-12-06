import streamlit as st

from auth import get_authenticated_client


TABLE = "graph_assessment_attempts"


def get_user_id():

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise RuntimeError(
            "Student is not authenticated."
        )

    return str(user_id)


def save_graph_attempt(attempt):

    client = get_authenticated_client()

    row = {
        "id": attempt["attempt_id"],
        "user_id": get_user_id(),
        "scenario_id": attempt["scenario_id"],
        "assessment_version":
            attempt["assessment_version"],
        "dataset_signature":
            attempt["dataset_signature"],
        "attempt_number":
            attempt["attempt_number"],
        "duration_seconds":
            attempt.get("duration_seconds"),
        "answers": attempt["answers"],
        "results": attempt["results"],
        "created_at": attempt["created_at"]
    }

    return (
        client.table(TABLE)
        .insert(row)
        .execute()
        .data
    )


def save_conceptual_result(
    attempt_id,
    assessment,
    assessed_at
):

    client = get_authenticated_client()

    result = (
        client.table(TABLE)
        .update({
            "conceptual_assessment": assessment,
            "conceptual_assessed_at": assessed_at
        })
        .eq("id", attempt_id)
        .eq("user_id", get_user_id())
        .execute()
    )

    if not result.data:
        raise RuntimeError(
            "Conceptual assessment could not be saved."
        )

    return result.data


def get_graph_attempts():

    client = get_authenticated_client()

    user_id = get_user_id()

    rows = []
    offset = 0
    page_size = 500

    while True:

        result = (
            client.table(TABLE)
            .select("*")
            .eq("user_id", user_id)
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

    for row in rows:
        row["attempt_id"] = row.pop("id")

    return rows
