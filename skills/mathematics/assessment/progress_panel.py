from skills.translations import skill_text
import streamlit as st

from skills.mathematics.assessment.history_renderer import (
    render_linearisation_history
)

from skills.mathematics.assessment.competency_renderer import (
    render_competency_analysis
)


def render_linearisation_progress():

    if not st.session_state.get("user_id"):
        return

    st.markdown("## Graph Linearisation")

    st.caption(
        "Independent assessment results "
        "and individual learning recommendations"
    )

    history, competencies = st.tabs([
        "Assessment History",
        "Competency Analysis"
    ])

    with history:

        try:
            render_linearisation_history()

        except Exception as error:

            st.warning(
                skill_text("Assessment history is temporarily unavailable.")
            )

            print(
                "Assessment history error:",
                type(error).__name__
            )

    with competencies:

        try:
            render_competency_analysis()

        except Exception as error:

            st.warning(
                skill_text("Competency analysis is temporarily unavailable.")
            )

            print(
                "Competency analysis error:",
                type(error).__name__
            )
