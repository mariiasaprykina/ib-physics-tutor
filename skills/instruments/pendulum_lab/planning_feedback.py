from .localization import planning_label
from skills.translations import skill_text

import streamlit as st

from .rubric import SCORE_DESCRIPTORS


def render_planning_feedback(record):

    if record is None:

        st.info(
            skill_text("Submit your investigation plan "
            "to receive personalised feedback.")
        )

        return

    assessment = record["assessment"]

    st.header(skill_text("Formative Assessment"))

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("Total score"),
        f'{assessment["total_score"]}/'
        f'{assessment["maximum_score"]}'
    )

    c2.metric(
        skill_text("Diagnostic result"),
        f'{assessment["percentage"]:.1f}%'
    )

    c3.metric(
        skill_text("Attempt"),
        record["attempt_number"]
    )

    st.progress(
        assessment["percentage"] / 100
    )

    for section in assessment["sections"]:

        title = planning_label(section["section_id"])

        score = section["score"]

        with st.expander(
            f"{title} — {score}/3",
            expanded=score < 2
        ):

            st.write(
                skill_text(SCORE_DESCRIPTORS[score])
            )

            st.progress(score / 3)

            st.markdown(skill_text("**Submitted answer**"))

            st.text(
                record["student_plan"].get(
                    section["section_id"], ""
                )
            )

            st.markdown(skill_text("**Strengths**"))
            st.write(section["strengths"])

            st.markdown(skill_text("**Area for improvement**"))
            st.write(section["improvement"])

            st.markdown(skill_text("**Guiding question**"))
            st.info(section["guiding_question"])

    st.caption(
        skill_text("AI-generated formative feedback. "
        "This is not an official IB grade.")
    )
