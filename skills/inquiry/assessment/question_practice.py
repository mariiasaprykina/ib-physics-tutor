from skills.translations import skill_text
import streamlit as st

from skills.instruments.ruler_lab.investigation_repository import (
    create_investigation,
    get_investigations,
    get_investigation
)

from skills.inquiry.assessment.question_renderer import (
    render_research_question_assessment
)


def render_question_practice():

    user_id = st.session_state.get("user_id")

    if not user_id:
        st.warning(skill_text("Please sign in."))
        return

    prefix = f"rq_practice_{user_id}"

    st.subheader("Research question practice")

    st.caption(
        "Formulate, evaluate and improve "
        "your research question."
    )

    try:
        investigations = get_investigations()

    except Exception as exc:
        st.error(skill_text("Could not load investigations."))
        print(type(exc).__name__)
        return

    if st.button(
        "Start new practice",
        key=f"{prefix}_new",
        type="primary"
    ):

        try:
            row = create_investigation()

            st.session_state[
                f"{prefix}_selected"
            ] = row["id"]

            st.rerun()

        except Exception as exc:
            st.error(skill_text("Could not start practice."))
            print(type(exc).__name__)

    if not investigations:

        st.info(
            skill_text("Start a new practice to formulate "
            "your first research question.")
        )

        return

    records = {
        row["id"]: row
        for row in investigations
    }

    options = list(records)

    selected_key = f"{prefix}_selected"

    if st.session_state.get(selected_key) not in options:
        st.session_state[selected_key] = options[0]

    selected_id = st.selectbox(
        "Select practice session",
        options=options,
        format_func=lambda item: (
            f"{records[item]['created_at'][:10]} · "
            f"{records[item]['status']} · "
            f"{item[:8]}"
        ),
        key=selected_key
    )

    try:

        investigation = get_investigation(
            selected_id
        )

    except Exception as exc:

        st.error(skill_text("Could not open practice."))
        print(type(exc).__name__)
        return

    if investigation:

        render_research_question_assessment(
            investigation
        )
