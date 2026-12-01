from uuid import UUID

import streamlit as st

from auth import get_authenticated_client


def save_explore_observation(
    observation_id,
    session_id,
    skill_id,
    experiment_id,
    mode,
    parameters,
    results,
    model_version="1.0",
    investigation_id=None
):

    observation_id = str(UUID(str(observation_id)))
    session_id = str(UUID(str(session_id)))

    client = get_authenticated_client()
    user_id = st.session_state["user_id"]

    if investigation_id is not None:

        investigation_id = str(
            UUID(str(investigation_id))
        )

    row = {
        "id": observation_id,
        "user_id": user_id,
        "session_id": session_id,
        "skill_id": skill_id,
        "experiment_id": experiment_id,
        "mode": mode,
        "parameters": parameters,
        "results": results,
        "model_version": model_version,
        "investigation_id": investigation_id
    }

    existing = (
        client
        .table("skill_explore_observations")
        .select("*")
        .eq("id", observation_id)
        .eq("user_id", user_id)
        .execute()
    )

    if existing.data:

        saved = existing.data[0]

        if any(
            saved.get(key) != value
            for key, value in row.items()
        ):
            raise ValueError("Observation ID conflict")

        return saved

    if investigation_id is not None:

        investigation = (
            client
            .table("skill_investigations")
            .select("id,status")
            .eq("id", investigation_id)
            .eq("user_id", user_id)
            .eq("skill_id", skill_id)
            .eq("experiment_id", experiment_id)
            .eq("status", "in_progress")
            .limit(1)
            .execute()
        )

        if not investigation.data:
            raise ValueError(
                "Invalid or completed investigation"
            )

    response = (
        client
        .table("skill_explore_observations")
        .insert(row)
        .execute()
    )

    if not response.data:
        raise RuntimeError(
            "Observation was not confirmed"
        )

    return response.data[0]


def get_explore_observations(
    skill_id=None,
    investigation_id=None,
    free_only=False
):

    if free_only and investigation_id is not None:
        raise ValueError("Conflicting observation filters")

    client = get_authenticated_client()
    user_id = st.session_state["user_id"]

    rows = []
    offset = 0
    page_size = 500

    while True:

        query = (
            client
            .table("skill_explore_observations")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .order("id", desc=True)
        )

        if skill_id is not None:
            query = query.eq("skill_id", skill_id)

        if investigation_id is not None:
            query = query.eq(
                "investigation_id",
                investigation_id
            )

        if free_only:
            query = query.is_(
                "investigation_id",
                "null"
            )

        response = query.range(
            offset,
            offset + page_size - 1
        ).execute()

        batch = response.data or []
        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows
