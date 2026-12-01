from uuid import uuid4
from datetime import datetime, timezone

import streamlit as st

from auth import get_authenticated_client


TABLE = "skill_investigations"

SKILL_ID = "T1.01"
EXPERIMENT_ID = "LEN-RULER-01"
CONTENT_VERSION = "1.0"

RESEARCH_QUESTION = (
    "How does the thickness of an object "
    "affect parallax length error?"
)

EDITABLE_FIELDS = {
    "hypothesis",
    "independent_variable",
    "dependent_variable",
    "controlled_variables",
    "procedure",
    "graph_analysis",
    "conclusion",
    "evaluation",
}


def get_context():

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise RuntimeError("Authentication required.")

    client = get_authenticated_client()

    return client, user_id


def create_investigation():

    client, user_id = get_context()

    row = {
        "id": str(uuid4()),
        "user_id": user_id,
        "skill_id": SKILL_ID,
        "experiment_id": EXPERIMENT_ID,
        "research_question": RESEARCH_QUESTION,
        "status": "in_progress",
        "content_version": CONTENT_VERSION,
        "controlled_variables": [],
    }

    result = (
        client.table(TABLE)
        .insert(row)
        .execute()
    )

    if not result.data:
        raise RuntimeError(
            "Investigation could not be created."
        )

    return result.data[0]


def get_investigations():

    client, user_id = get_context()

    result = (
        client.table(TABLE)
        .select("*")
        .eq("user_id", user_id)
        .eq("skill_id", SKILL_ID)
        .eq("experiment_id", EXPERIMENT_ID)
        .order("updated_at", desc=True)
        .execute()
    )

    return result.data or []


def get_investigation(investigation_id):

    client, user_id = get_context()

    result = (
        client.table(TABLE)
        .select("*")
        .eq("id", investigation_id)
        .eq("user_id", user_id)
        .eq("skill_id", SKILL_ID)
        .eq("experiment_id", EXPERIMENT_ID)
        .limit(1)
        .execute()
    )

    if not result.data:
        return None

    return result.data[0]


def save_investigation(investigation_id, values):

    client, user_id = get_context()

    changes = {
        key: value
        for key, value in values.items()
        if key in EDITABLE_FIELDS
    }

    changes["updated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    result = (
        client.table(TABLE)
        .update(changes)
        .eq("id", investigation_id)
        .eq("user_id", user_id)
        .eq("skill_id", SKILL_ID)
        .eq("experiment_id", EXPERIMENT_ID)
        .eq("status", "in_progress")
        .execute()
    )

    if not result.data:
        raise RuntimeError(
            "Investigation could not be updated."
        )

    return result.data[0]


def get_investigation_observations(investigation_id):

    client, user_id = get_context()

    rows = []
    offset = 0
    page_size = 500

    while True:

        result = (
            client.table("skill_explore_observations")
            .select("*")
            .eq("user_id", user_id)
            .eq("investigation_id", investigation_id)
            .eq("skill_id", SKILL_ID)
            .eq("experiment_id", EXPERIMENT_ID)
            .order("created_at")
            .order("id")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        batch = result.data or []
        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows


def complete_investigation(investigation_id):

    from skills.inquiry.validation import (
        validate_investigation
    )

    client, user_id = get_context()

    investigation = get_investigation(
        investigation_id
    )

    if not investigation:
        raise ValueError("Investigation not found.")

    if investigation["status"] == "completed":
        return investigation

    observations = get_investigation_observations(
        investigation_id
    )

    validation = validate_investigation(
        investigation,
        observations
    )

    if not validation["ready"]:
        raise ValueError(
            "Investigation is incomplete."
        )

    result = (
        client.table(TABLE)
        .update({
            "status": "completed",
            "updated_at": (
                datetime.now(timezone.utc).isoformat()
            )
        })
        .eq("id", investigation_id)
        .eq("user_id", user_id)
        .eq("skill_id", SKILL_ID)
        .eq("experiment_id", EXPERIMENT_ID)
        .eq("status", "in_progress")
        .execute()
    )

    if not result.data:
        raise RuntimeError(
            "Completion was not confirmed."
        )

    return result.data[0]
