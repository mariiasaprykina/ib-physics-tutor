import pandas as pd
import streamlit as st

from skills.translations import skill_text

from skills.inquiry.tutor.repository import (
    get_tutor_events
)


def render_support_dashboard():

    st.subheader(
        skill_text("Adaptive Learning Analytics")
    )

    try:
        rows = get_tutor_events()

    except Exception:
        st.warning(
            skill_text("Support statistics unavailable.")
        )
        return

    rows = [
        row for row in rows
        if row.get("support_level") in (1, 2, 3, 4)
    ]

    if not rows:

        st.info(
            skill_text("No adaptive learning data yet.")
        )

        return

    df = pd.DataFrame(rows)

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        utc=True
    )

    df = df.sort_values("created_at")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("Average support level"),
        f"{df['support_level'].mean():.2f}"
    )

    c2.metric(
        skill_text("Minimal guidance requests"),
        int((df["support_level"] == 1).sum())
    )

    c3.metric(
        skill_text("Intensive guidance requests"),
        int((df["support_level"] == 4).sum())
    )

    st.markdown(
        "### " + skill_text("Support level distribution")
    )

    distribution = (
        df["support_level"]
        .value_counts()
        .reindex([1, 2, 3, 4], fill_value=0)
        .sort_index()
    )

    distribution_chart = (
        distribution.rename_axis(
            skill_text("Support level")
        )
        .reset_index(
            name=skill_text("Number of requests")
        )
    )

    st.bar_chart(
        distribution_chart,
        x=skill_text("Support level"),
        y=skill_text("Number of requests"),
        color="#A3D62E"
    )

    selected_skill = st.selectbox(
        skill_text("Select skill"),
        sorted(df["skill_id"].unique()),
        key="adaptive_dashboard_skill"
    )

    selected = df[
        df["skill_id"] == selected_skill
    ]

    session_id = st.selectbox(
        skill_text("Select learning session"),
        selected["session_id"].unique(),
        key="adaptive_dashboard_session"
    )

    trajectory = selected[
        selected["session_id"] == session_id
    ].sort_values("request_number")

    st.markdown(
        "### " + skill_text("Support trajectory")
    )

    trajectory_chart = trajectory.rename(
        columns={
            "request_number": skill_text("Request number"),
            "support_level": skill_text("Support level")
        }
    )

    st.line_chart(
        trajectory_chart,
        x=skill_text("Request number"),
        y=skill_text("Support level"),
        color="#A3D62E"
    )

    st.caption(
        skill_text(
            "A lower support level does not necessarily "
            "indicate greater learning achievement."
        )
    )
