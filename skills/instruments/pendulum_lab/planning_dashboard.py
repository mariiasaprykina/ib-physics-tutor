from skills.translations import skill_text
from .localization import planning_label, localized_dataframe

import pandas as pd
import streamlit as st

from .planning_history import (
    get_assessment_history
)


def render_planning_progress():

    history = get_assessment_history()

    if not history:

        st.info(
            skill_text(
            "Complete your first assessment "
            "to view learning progress."
        )
        )

        return

    first = history[0]["assessment"]
    latest = history[-1]["assessment"]

    improvement = (
        latest["percentage"]
        - first["percentage"]
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("Initial assessment"),
        f'{first["percentage"]:.1f}%'
    )

    c2.metric(
        skill_text("Latest assessment"),
        f'{latest["percentage"]:.1f}%'
    )

    c3.metric(
        skill_text("Score change"),
        f"{improvement:+.1f} pp"
    )

    frame = pd.DataFrame([
        {
            "Attempt": record["attempt_number"],
            "Score (%)": record[
                "assessment"
            ]["percentage"]
        }
        for record in history
    ])

    st.line_chart(
        localized_dataframe(frame).set_index(skill_text("Attempt"))
    )

    st.caption(
        skill_text(
            "These scores represent formative AI "
            "assessment, not official IB grades."
        )
    )

    st.subheader(skill_text("Skill development"))

    initial_scores = {
        section["section_id"]: section["score"]
        for section in first["sections"]
    }

    latest_scores = {
        section["section_id"]: section["score"]
        for section in latest["sections"]
    }

    comparison = pd.DataFrame([
        {
            "Skill": planning_label(skill),

            "Initial": initial_scores[skill],

            "Latest": latest_scores[skill],

            "Change": (
                latest_scores[skill]
                - initial_scores[skill]
            )
        }

        for skill in initial_scores
    ])

    st.dataframe(
        localized_dataframe(comparison),
        hide_index=True,
        use_container_width=True
    )
