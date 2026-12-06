from skills.data_analysis.learning_dashboard import render_graph_learning_dashboard

import streamlit as st

from skills.progress.dashboard import render_progress

from skills.progress.repository import (
    get_skill_attempts
)

from skills.translations import skill_text

from skills.inquiry.tutor.dashboard import (
    render_tutor_dashboard
)

from skills.inquiry.tutor.support_dashboard import (
    render_support_dashboard
)

from skills.inquiry.tutor.outcomes_dashboard import (
    render_learning_outcomes
)


render_progress()


if st.session_state.get("user_id"):

    st.divider()

    try:

        rows = get_skill_attempts()

    except Exception:

        st.warning(
            skill_text("Learning outcomes unavailable.")
        )

    else:

        rows = [
            row for row in rows
            if row.get("activity_type") in (
                "learn", "practice"
            )
        ]

        skill_ids = sorted({
            row["skill_id"]
            for row in rows
            if row.get("skill_id")
        })

        selected_skill = st.selectbox(
            skill_text("Filter learning outcomes by skill"),
            options=[None] + skill_ids,
            format_func=lambda value: (
                skill_text("All skills")
                if value is None
                else value
            ),
            key="learning_outcomes_skill"
        )

        if selected_skill is not None:

            rows = [
                row for row in rows
                if row.get("skill_id") == selected_skill
            ]

        render_learning_outcomes(rows)

    st.divider()

    render_tutor_dashboard()

    st.divider()

    render_support_dashboard()


    st.divider()

    render_graph_learning_dashboard()


# Graph Linearisation — Individual Progress

from skills.mathematics.assessment.progress_panel import (
    render_linearisation_progress
)

if st.session_state.get("user_id"):

    st.divider()

    with st.expander(
        skill_text("Graph Linearisation — Learning Progress"),
        expanded=False
    ):

        render_linearisation_progress()
