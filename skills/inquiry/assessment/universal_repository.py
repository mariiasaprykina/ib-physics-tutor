import streamlit as st

from auth import get_authenticated_client

from skills.inquiry.assessment.registry import (
    get_assessment_definition
)

from skills.instruments.ruler_lab.investigation_repository import (
    get_investigation
)


TABLE = "inquiry_assessments"


def save_inquiry_assessment(
    investigation_id,
    result
):

    user_id = st.session_state["user_id"]
    client = get_authenticated_client()

    skill_id = result["skill_id"]

    definition = get_assessment_definition(
        skill_id
    )

    investigation = get_investigation(
        investigation_id
    )

    if not investigation:
        raise ValueError("Investigation not found")

    if investigation["experiment_id"] != result["experiment_id"]:
        raise ValueError("Experiment mismatch")

    if result["experiment_id"] not in definition["experiments"]:
        raise ValueError("Unsupported experiment")

    if result["assessment_type"] != definition["assessment_type"]:
        raise ValueError("Assessment type mismatch")

    row = {
        "user_id": user_id,
        "investigation_id": investigation_id,
        "skill_id": skill_id,
        "experiment_id": result["experiment_id"],
        "assessment_type": result["assessment_type"],
        "submission": result["submission"],
        "total_score": result["total_score"],
        "maximum_score": result["maximum_score"],
        "criterion_scores": result["criteria"],
        "physical_consistency": result.get(
            "physical_consistency"
        ),
        "feedback": {
            "strengths": result["strengths"],
            "guiding_questions": result["guiding_questions"],
            "summary": result["summary"]
        },
        "rubric_id": result["rubric_id"],
        "rubric_version": result["rubric_version"],
        "context_version": result["context_version"],
        "engine_version": result["engine_version"],
        "physical_model_version": (
            result["context_version"]
            if definition["context_type"] == "model"
            else None
        ),
        "prompt_version": None,
        "review_required": result["review_required"],
        "ai_model": result["model"],
        "response_id": result["response_id"],
        "feedback_language": result["feedback_language"]
    }

    existing = (
        client.table(TABLE)
        .select("*")
        .eq("user_id", user_id)
        .eq("response_id", result["response_id"])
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

    if investigation["status"] != "in_progress":
        raise ValueError("Investigation is completed")

    response = (
        client.table(TABLE)
        .insert(row)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Assessment was not saved")

    return response.data[0]


def get_inquiry_assessments(
    investigation_id=None,
    skill_id=None
):

    user_id = st.session_state["user_id"]
    client = get_authenticated_client()

    rows = []
    offset = 0
    page_size = 500

    while True:

        query = (
            client.table(TABLE)
            .select("*")
            .eq("user_id", user_id)
        )

        if investigation_id is not None:

            query = query.eq(
                "investigation_id",
                investigation_id
            )

        if skill_id is not None:

            query = query.eq(
                "skill_id",
                skill_id
            )

        response = (
            query
            .order("created_at")
            .order("id")
            .range(
                offset,
                offset + page_size - 1
            )
            .execute()
        )

        batch = response.data or []

        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows
