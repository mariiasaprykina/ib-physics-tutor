import streamlit as st

from .assessment_config import GRAPH_SKILLS
from .assessment_metrics import (
    calculate_assessment_metrics
)


def render_assessment_results(results):

    metrics = calculate_assessment_metrics(
        results
    )

    st.markdown(
        '<div style="background:#171717;'
        'padding:25px;border-radius:20px;">'
        '<div style="color:#C5F542;">'
        'SCIENCEHUB / SKILL ASSESSMENT'
        '</div>'
        '<h2 style="color:white;margin:0;">'
        'Graph Analysis Assessment'
        '</h2></div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    accuracy = metrics["accuracy"]

    c1.metric(
        "Accuracy",
        f"{accuracy:.0f}%"
        if accuracy is not None
        else "Not assessed"
    )

    c2.metric(
        "Assessment coverage",
        f'{metrics["coverage"]:.0f}%'
    )

    result_map = {
        item["skill_id"]: item
        for item in results
    }

    for skill_id, skill in GRAPH_SKILLS.items():

        result = result_map.get(skill_id, {})

        correct = result.get("correct")

        if correct is None:

            status = "Not assessed"
            background = "#F0F0EE"

        elif correct:

            status = "Correct"
            background = "#E4F6B6"

        else:

            status = "Needs improvement"
            background = "#FFE4C7"

        st.markdown(
            f'<div style="background:{background};'
            'padding:16px;border-radius:14px;'
            'margin:8px 0;color:#171717;">'
            f'<b>{skill_id} — {skill["title"]}</b>'
            f'<br>{status}</div>',
            unsafe_allow_html=True
        )

        if result.get("feedback_code"):

            st.caption(
                result["feedback_code"]
                .replace("_", " ")
            )
