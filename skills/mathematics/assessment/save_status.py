from skills.translations import skill_text

import streamlit as st

from skills.mathematics.assessment.session_service import (
    initialise_assessment_session,
    finalise_assessment_session
)


def render_assessment_save_status(
    state,
    task,
    result,
    level,
    key
):

    if not st.session_state.get("user_id"):

        st.info(
            skill_text("Sign in to save your assessment "
            "to your individual learning profile.")
        )

        return

    if state.get("result_saved"):

        st.success(
            skill_text("Assessment saved to your learning profile.")
        )

        return

    if st.button(
        skill_text("Save assessment result"),
        key=f"{key}_save_assessment",
        type="primary"
    ):

        try:

            initialise_assessment_session(
                state, task, level
            )

            saved = finalise_assessment_session(
                state, task, result
            )

            if saved:
                st.rerun()

        except Exception as error:

            state["save_error"] = type(error).__name__

    if state.get("save_error"):

        st.warning(
            skill_text("Your result has not been saved yet. "
            "Please try again before leaving this page.")
        )
