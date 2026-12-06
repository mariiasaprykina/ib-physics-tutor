from skills.translations import skill_text
import streamlit as st

from skills.inquiry.assessment.engine import (
    load_assessment_resources
)


def render_inquiry_result(row):

    definition, rubric, context = (
        load_assessment_resources(
            row["skill_id"],
            row["experiment_id"]
        )
    )

    st.markdown(
        "### " + definition["title"]
    )

    if row.get("review_required") is True:

        st.warning(
            skill_text("This assessment is provisional. "
            "Some supporting evidence requires review.")
        )

    elif row.get("review_required") is None:

        st.caption(
            "Evidence review status is unavailable "
            "for this earlier assessment."
        )

    st.metric(
        "Assessment score",
        f"{row['total_score']}/{row['maximum_score']}"
    )

    same_rubric = (
        row["rubric_id"] == rubric["rubric_id"]
        and row["rubric_version"] == rubric["version"]
    )

    if same_rubric:

        for criterion in rubric["criteria"]:

            key = criterion["id"]

            item = row["criterion_scores"].get(key)

            if item is None:
                continue

            score = item["score"]
            maximum = criterion["maximum_score"]

            st.progress(
                score / maximum,
                text=(
                    f"{criterion['title']}: "
                    f"{score}/{maximum}"
                )
            )

            st.text(item["feedback"])

            if (
                item.get("evidence")
                and item.get("evidence_status") == "verified"
            ):

                st.caption(
                    "Evidence: " + item["evidence"]
                )

    else:

        st.info(
            skill_text("This assessment uses an earlier "
            "rubric version.")
        )

        st.json(row["criterion_scores"])

    feedback = row["feedback"]

    if feedback.get("strengths"):

        st.markdown("#### Strengths")

        for item in feedback["strengths"]:
            st.text(item)

    if feedback.get("guiding_questions"):

        st.markdown("#### Think about it")

        for question in feedback["guiding_questions"]:
            st.info(question)

    st.caption(
        "AI-generated formative feedback. "
        "Not an official IB grade."
    )

    st.caption(
        f"Rubric: {row['rubric_version']} | "
        f"Engine: {row.get('engine_version') or 'Legacy'}"
    )
