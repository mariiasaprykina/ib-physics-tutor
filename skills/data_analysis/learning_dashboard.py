from skills.translations import skill_text
from .recommendations_dashboard import render_recommendations
from .history_dashboard import render_assessment_history
import pandas as pd
import streamlit as st

from .assessment_history import get_assessment_history

from .skill_profile import (
    build_skill_profile,
    calculate_domain_scores,
    get_normalized_results,
    CONCEPTUAL_SKILLS
)


def render_graph_learning_dashboard():

    st.markdown(
        '<div style="background:#171717;'
        'padding:25px;border-radius:20px;">'
        '<div style="color:#C5F542;">'
        'SCIENCEHUB / LEARNING ANALYTICS'
        '</div>'
        '<h2 style="color:white;margin:0;">'
        'Research Skills Profile'
        '</h2></div>',
        unsafe_allow_html=True
    )

    try:

        history = get_assessment_history()

    except Exception:

        st.warning(
            skill_text("Research skills history is temporarily "
            "unavailable. Please try again later.")
        )

        return

    if not history:

        st.info(
            skill_text("Complete a Graph Analysis Assessment "
            "to create your research skills profile.")
        )

        return

    profile = build_skill_profile(history)

    domains = calculate_domain_scores(profile)

    c1, c2, c3 = st.columns(3)

    c1.metric("Assessment attempts", len(history))

    for column, domain, title in [
        (c2, "structured", "Structured skills"),
        (c3, "conceptual", "Conceptual reasoning")
    ]:

        value = domains[domain]["score"]

        column.metric(
            title,
            f"{value:.1f}%"
            if value is not None
            else "Not assessed"
        )

        column.caption(
            f'{domains[domain]["assessed_skills"]} / '
            f'{domains[domain]["total_skills"]} skills'
        )

    st.subheader("Individual skills")

    for skill_id, skill in profile.items():

        value = skill["latest"]

        background = (
            "#E6DCFA"
            if skill_id in CONCEPTUAL_SKILLS
            else "#E4F6B6"
        )

        st.markdown(
            f'<div style="background:{background};'
            'padding:15px;border-radius:12px;'
            'color:#171717;margin-top:8px;">'
            f'<b>{skill_id} — {skill["title"]}</b>'
            '</div>',
            unsafe_allow_html=True
        )

        if value is None:

            st.caption("Not assessed yet")
            continue

        st.progress(value / 100)

        st.caption(
            f'Latest: {value:.1f}% | '
            f'Average: {skill["average"]:.1f}% | '
            f'Attempts: {skill["attempts"]}'
        )

    st.subheader("Learning progress")

    rows = []

    for index, attempt in enumerate(history, 1):

        scores = get_normalized_results(attempt)

        structured = [
            value for skill_id, value in scores.items()
            if skill_id not in CONCEPTUAL_SKILLS
        ]

        conceptual = [
            value for skill_id, value in scores.items()
            if skill_id in CONCEPTUAL_SKILLS
        ]

        rows.append({

            "Attempt": index,

            "Structured skills": (
                sum(structured) / len(structured)
                if structured else None
            ),

            "Conceptual reasoning": (
                sum(conceptual) / len(conceptual)
                if conceptual else None
            )
        })

    df = pd.DataFrame(rows)

    st.line_chart(
        df.set_index("Attempt"),
        color=["#A5CE39", "#8055C5"]
    )

    st.caption(
        "Scores describe performance on completed "
        "assessment tasks, not validated mastery."
    )


    st.divider()

    render_recommendations(profile)

    st.divider()

    render_assessment_history(history)
