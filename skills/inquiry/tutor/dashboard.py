import pandas as pd
import streamlit as st

from skills.translations import skill_text

from skills.inquiry.tutor.repository import (
    get_tutor_events
)

from skills.inquiry.tutor.analytics import (
    analyze_tutor_events
)


LABELS = {
    "start": "Starting guidance",
    "concept": "Conceptual explanation",
    "structure": "Answer structure",
    "example": "Similar example",
    "improve": "Answer improvement",
    "custom": "Custom request"
}


def render_tutor_dashboard():

    st.subheader(
        skill_text("AI Learning Analytics")
    )

    try:
        rows = get_tutor_events()

    except Exception as error:
        st.error(
            skill_text(
                "AI learning statistics could not be loaded."
            )
        )
        print(type(error).__name__)
        return

    if not rows:

        st.info(
            skill_text(
                "No AI assistance recorded yet."
            )
        )

        return

    stats = analyze_tutor_events(rows)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("AI interactions"),
        stats["total_requests"]
    )

    c2.metric(
        skill_text("Skills supported"),
        stats["unique_skills"]
    )

    c3.metric(
        skill_text("Learning sessions"),
        stats["unique_sessions"]
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        skill_text("Learn interactions"),
        stats["learn_requests"]
    )

    c5.metric(
        skill_text("Practice interactions"),
        stats["practice_requests"]
    )

    c6.metric(
        skill_text("Requests with a draft"),
        f"{stats['draft_percentage']:.0f}%"
    )

    st.markdown(
        "### " + skill_text("Types of requested assistance")
    )

    chart = pd.DataFrame([
        {
            "Assistance": skill_text(
                LABELS.get(key, key)
            ),
            "Requests": count
        }
        for key, count in
        stats["assistance_types"].items()
    ])

    st.bar_chart(
        chart,
        x="Assistance",
        y="Requests",
        horizontal=True,
        color="#89AE35"
    )

    st.markdown(
        "### " + skill_text("AI assistance by skill")
    )

    skill_chart = pd.DataFrame([
        {
            "Skill": skill_id,
            "Requests": count
        }
        for skill_id, count in stats["skills"].items()
    ])

    st.bar_chart(
        skill_chart,
        x="Skill",
        y="Requests"
    )

    frame = pd.DataFrame(rows)

    frame["Date"] = pd.to_datetime(
        frame["created_at"],
        utc=True
    ).dt.date

    daily = (
        frame.groupby(
            ["Date", "learning_mode"]
        )
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )

    st.markdown(
        "### " + skill_text("AI assistance over time")
    )

    st.line_chart(daily)

    st.caption(
        skill_text(
            "Assistance frequency is not a direct measure "
            "of learning achievement."
        )
    )
