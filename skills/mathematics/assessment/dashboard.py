from skills.translations import skill_text
import streamlit as st
import pandas as pd

from skills.mathematics.assessment.analytics import (
    analyse_assessment_history,
)


def render_mathematics_assessment_dashboard(records):

    st.subheader("Graph Linearisation Analytics")

    analytics = analyse_assessment_history(records)

    if analytics is None:

        st.info(skill_text("No completed assessments yet."))
        return

    cols = st.columns(4)

    cols[0].metric(
        "Assessments",
        analytics["completed_assessments"]
    )

    cols[1].metric(
        "Average",
        f"{analytics['average_percentage']}%"
    )

    cols[2].metric(
        "Best result",
        f"{analytics['best_percentage']}%"
    )

    improvement = analytics["improvement"]

    cols[3].metric(
        "First-to-last change",
        f"{improvement:+.1f} pp"
        if improvement is not None
        else "—"
    )

    st.caption(
        f"Different tasks completed: "
        f"{analytics['unique_tasks']}"
    )

    st.markdown("### Assessment performance")

    data = pd.DataFrame([
        {
            "Attempt": index + 1,
            "Achievement (%)": row["percentage"]
        }
        for index, row in enumerate(
            analytics["history"]
        )
    ])

    st.line_chart(
        data,
        x="Attempt",
        y="Achievement (%)"
    )

    st.markdown("### Competency profile")

    for name, value in (
        analytics["competencies"].items()
    ):

        st.write(
            f"{name.replace('_', ' ').title()} "
            f"— {value}%"
        )

        st.progress(value / 100)

    st.markdown("### Assessment history")

    history = pd.DataFrame([
        {
            "Date": row["completed_at"][:10],
            "Task": row["task_id"],
            "Level": row["physics_level"],
            "Score": (
                f"{row['total_score']}/"
                f"{row['max_score']}"
            ),
            "Achievement (%)": row["percentage"],
            "Duration (min)": (
                round(row["duration_ms"] / 60000, 1)
                if row.get("duration_ms") is not None
                else None
            )
        }
        for row in reversed(analytics["history"])
    ])

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )
