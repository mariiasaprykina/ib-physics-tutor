import streamlit as st

from auth import get_authenticated_client

from skills.instruments.ruler_lab.investigation_repository import (
    get_investigation
)


TABLE = "inquiry_assessments"


def save_hypothesis_assessment(
    investigation_id,
    result
):

    user_id = st.session_state["user_id"]
    client = get_authenticated_client()

    investigation = get_investigation(
        investigation_id
    )

    if not investigation:
        raise ValueError("Investigation not found")

    if investigation["status"] != "in_progress":
        raise ValueError("Investigation is completed")

    if investigation["experiment_id"] != result["experiment_id"]:
        raise ValueError("Experiment mismatch")

    row = {
        "user_id": user_id,
        "investigation_id": investigation_id,
        "skill_id": "I1.03",
        "experiment_id": result["experiment_id"],
        "assessment_type": "hypothesis",
        "submission": result["hypothesis"],
        "total_score": result["total_score"],
        "maximum_score": result["maximum_score"],
        "criterion_scores": result["criteria"],
        "physical_consistency": result["physical_consistency"],
        "feedback": {
            "strengths": result["strengths"],
            "guiding_questions": result["guiding_questions"],
            "summary": result["summary"]
        },
        "rubric_id": result["rubric_id"],
        "rubric_version": result["rubric_version"],
        "physical_model_version": result["physical_model_version"],
        "prompt_version": result["prompt_version"],
        "ai_model": result["model"],
        "response_id": result["response_id"],
        "feedback_language": result["feedback_language"]
    }

    existing = (
        client.table(TABLE)
        .select("*")
        .eq("response_id", result["response_id"])
        .eq("user_id", user_id)
        .execute()
    )

    if existing.data:

        saved = existing.data[0]

        if any(
            saved.get(key) != value
            for key, value in row.items()
        ):
            raise ValueError("Assessment ID conflict")

        return saved

    response = (
        client.table(TABLE)
        .insert(row)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Assessment was not saved")

    return response.data[0]


def get_hypothesis_assessments(investigation_id):

    client = get_authenticated_client()
    user_id = st.session_state["user_id"]

    rows = []
    offset = 0
    page_size = 500

    while True:

        response = (
            client.table(TABLE)
            .select("*")
            .eq("user_id", user_id)
            .eq("investigation_id", investigation_id)
            .eq("skill_id", "I1.03")
            .eq("assessment_type", "hypothesis")
            .order("created_at")
            .order("id")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        batch = response.data or []
        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows
