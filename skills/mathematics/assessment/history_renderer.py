from skills.translations import skill_text
import pandas as pd
import streamlit as st

from skills.progress.repository import (
    get_assessment_sessions
)

from skills.mathematics.assessment.history import (
    build_assessment_history,
    calculate_history_metrics
)


def render_linearisation_history():

    st.subheader("Graph Linearisation Assessment")

    sessions = get_assessment_sessions("T3.27")

    history = build_assessment_history(sessions)

    if not history:
        st.info(skill_text("No completed assessments yet."))
        return

    levels = sorted({
        row["physics_level"]
        for row in history
        if row["physics_level"]
    })

    selected_level = st.selectbox(
        "Physics level",
        ["All levels"] + levels,
        key="linearisation_history_level"
    )

    if selected_level != "All levels":

        history = [
            row for row in history
            if row["physics_level"] == selected_level
        ]

    metrics = calculate_history_metrics(history)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Completed",
        metrics["completed"]
    )

    c2.metric(
        "Latest score",
        f"{metrics['latest']}%"
    )

    c3.metric(
        "Best score",
        f"{metrics['best']}%"
    )

    c4.metric(
        "Average",
        f"{metrics['average']}%"
    )

    frame = pd.DataFrame(history)

    frame["Assessment"] = range(
        1, len(frame) + 1
    )

    st.markdown("### Assessment history")

    st.line_chart(
        frame.set_index("Assessment")["percentage"]
    )

    st.caption(
        "Changes in scores may reflect differences "
        "in task difficulty as well as learning progress."
    )

    st.dataframe(
        frame[[
            "completed_at",
            "task_id",
            "physics_level",
            "total_score",
            "maximum_score",
            "percentage",
            "rubric_version"
        ]],
        use_container_width=True,
        hide_index=True
    )
