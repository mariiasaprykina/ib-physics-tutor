from skills.translations import skill_text
from html import escape

import pandas as pd
import streamlit as st

from skills.progress.repository import (
    get_assessment_sessions
)

from skills.progress.assessment_analytics import (
    assessment_history,
    assessment_metrics,
    assessment_competencies
)


COMPETENCIES = {
    "LEN.01": "Unit conversion",
    "LEN.02": "Scale interpretation",
    "LEN.03": "Length calculation",
    "LEN.04": "Absolute rounding bound",
    "LEN.05": "Percentage uncertainty",
    "LEN.06": "Parallax",
    "LEN.07": "Accuracy and precision"
}


def render_assessment_dashboard(
    skill_id,
    all_rows
):

    st.html(f"""
        <div style="
            background:#202420;
            color:white;
            border-radius:18px;
            padding:26px;
            margin-bottom:16px;
        ">
            <div style="
                color:#C6F432;
                font-size:11px;
                font-weight:700;
                letter-spacing:2px;
            ">
                {escape(skill_text('SCIENCEHUB · ASSESSMENT ANALYTICS'))}
            </div>

            <h2 style="
                color:white;
                margin:12px 0;
            ">
                {escape(skill_text('Independent performance'))}
            </h2>

            <div style="color:#DCE1D5;">
                {escape(skill_text('Track your assessment results over time.'))}
            </div>
        </div>
    """)

    try:

        sessions = get_assessment_sessions(
            skill_id
        )

    except Exception:

        st.error(
            skill_text("Assessment history could not be loaded.")
        )

        return

    from skills.progress.assessment_analytics import (
        early_assessment_history
    )

    early_history = early_assessment_history(
        sessions, all_rows
    )

    if early_history:

        st.markdown(
            skill_text('### Early-finished assessments')
        )

        c1, c2 = st.columns(2)

        c1.metric(
            skill_text('Finished early'),
            len(early_history)
        )

        c2.metric(
            skill_text('Latest completion'),
            f"{early_history[0]['completion']:g}%"
        )

        early_table = pd.DataFrame([
            {
                "Date": item["date"][:10],
                "Version": item["version"],
                "Answered": (
                    f"{item['answered']}/{item['total']}"
                ),
                "Correct": item["correct"],
                "Incorrect": item["incorrect"],
                "Unanswered": item["unanswered"],
                "Score": f"{item['score']:g}%",
                "Accuracy": (
                    f"{item['accuracy']:g}%"
                    if item["accuracy"] is not None
                    else "—"
                )
            }
            for item in early_history
        ])

        st.dataframe(
            early_table,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            skill_text('Early-finished assessments are excluded from completed-test performance trends.')
        )

        st.divider()

    history = assessment_history(
        sessions, all_rows
    )

    if not history:

        st.info(
            skill_text("Complete your first assessment "
            "to unlock performance analytics.")
        )

        return

    versions = sorted({
        item["version"]
        for item in history
    })

    version = st.selectbox(
        skill_text('Assessment version'),
        options=versions,
        index=len(versions)-1,
        key=f"assessment_version_{skill_id}"
    )

    history = [
        item for item in history
        if item["version"] == version
    ]

    metrics = assessment_metrics(history)

    change = metrics["score_change"]

    change_text = (
        f"{change:+.1f} pp"
        if change is not None
        else "—"
    )

    cards = [
        (
            "Latest score",
            f"{metrics['latest_score']:g}%",
            "#EDF4DA",
            "#597B21",
            "◎"
        ),
        (
            "Best score",
            f"{metrics['best_score']:g}%",
            "#EAF2FC",
            "#3165A4",
            "★"
        ),
        (
            "Completed tests",
            str(metrics["completed"]),
            "#F1EAFB",
            "#8253AC",
            "✓"
        ),
        (
            "Score change",
            change_text,
            "#FFF3DB",
            "#A27627",
            "↗"
        )
    ]

    columns = st.columns(2)

    for index, card in enumerate(cards):

        title, value, background, accent, icon = card

        with columns[index % 2]:

            st.html(f"""
                <div style="
                    background:{background};
                    color:#202420;
                    border-radius:16px;
                    padding:22px;
                    min-height:135px;
                    margin-bottom:10px;
                ">
                    <div style="
                        color:{accent};
                        font-size:24px;
                    ">{icon}</div>

                    <div style="
                        font-size:13px;
                        margin-top:8px;
                    ">{escape(title)}</div>

                    <div style="
                        font-size:32px;
                        font-weight:750;
                    ">{escape(value)}</div>
                </div>
            """)

    st.caption(
        skill_text('Score change compares the first and latest completed tests of the selected version.')
    )

    st.divider()

    st.markdown(
        skill_text('### Assessment performance over time')
    )

    import altair as alt

    df = pd.DataFrame([
        {
            "Test": index + 1,
            "Score": item["score"],
            "Correct": item["correct"],
            "Questions": item["total"],
            "Date": item["date"][:10]
        }
        for index, item in enumerate(history)
    ])

    chart = alt.Chart(df).mark_line(
        point=True,
        color="#729523",
        strokeWidth=3
    ).encode(
        x=alt.X(
            "Test:O",
            title=skill_text('Assessment attempt')
        ),
        y=alt.Y(
            "Score:Q",
            title=skill_text('Score (%)'),
            scale=alt.Scale(domain=[0, 100])
        ),
        tooltip=[
            "Test:O",
            "Date:N",
            "Score:Q",
            "Correct:Q",
            "Questions:Q"
        ]
    ).properties(height=280)

    st.altair_chart(
        chart,
        use_container_width=True
    )

    st.divider()

    st.markdown(
        skill_text('### Latest assessment · Competency breakdown')
    )

    profile = assessment_competencies(
        history[-1]["answers"]
    )

    review = []

    for item in profile:

        name = COMPETENCIES.get(
            item["competency_id"],
            item["competency_id"]
        )

        correct = item["correct"]
        total = item["total"]
        score = item["score"]

        color = (
            "#A4C92A" if correct == total
            else "#DBB45C" if correct > 0
            else "#CE7777"
        )

        if correct < total:
            review.append(name)

        st.html(f"""
            <div style="
                border:1px solid #DCE1D5;
                border-radius:12px;
                padding:16px;
                margin-bottom:8px;
                background:white;
                color:#202420;
            ">
                <div style="
                    display:flex;
                    justify-content:space-between;
                    gap:12px;
                ">
                    <strong>{escape(name)}</strong>
                    <strong>{correct}/{total}</strong>
                </div>

                <div style="
                    height:8px;
                    background:#E7EAE2;
                    border-radius:20px;
                    margin-top:12px;
                ">
                    <div style="
                        height:8px;
                        width:{score}%;
                        background:{color};
                        border-radius:20px;
                    "></div>
                </div>
            </div>
        """)

    st.caption(
        skill_text('These results describe performance on the latest test, not competency mastery.')
    )

    st.divider()

    st.markdown(skill_text('### Assessment history'))

    table = pd.DataFrame([
        {
            "Test": index + 1,
            "Date": item["date"][:10],
            "Correct": (
                f"{item['correct']}/{item['total']}"
            ),
            "Score": f"{item['score']:g}%"
        }
        for index, item in enumerate(history)
    ])

    st.dataframe(
        table.iloc[::-1],
        hide_index=True,
        width="stretch"
    )

    st.markdown(skill_text('### Recommended revision'))

    if review:

        for name in review:
            st.markdown(f"- {name}")

    else:

        st.success(
            skill_text("All questions in the latest "
            "assessment were answered correctly.")
        )

    st.caption(
        skill_text('Repeated attempts use the same question bank. Score changes may reflect familiarity with the questions.')
    )
