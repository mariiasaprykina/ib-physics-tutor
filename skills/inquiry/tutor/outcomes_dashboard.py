import streamlit as st

from skills.translations import skill_text

from skills.inquiry.tutor.learning_metrics import (
    calculate_learning_metrics
)


def format_rate(value):

    if value is None:
        return skill_text("N/A")

    return f"{value:.1f}%"


def render_learning_outcomes(rows):

    st.subheader(
        skill_text("Learning Outcomes")
    )

    metrics = calculate_learning_metrics(rows)

    if metrics["attempted_tasks"] == 0:

        st.info(
            skill_text("No learning outcomes yet.")
        )

        return

    c1, c2 = st.columns(2)

    c1.metric(
        skill_text("Completion rate"),
        format_rate(metrics["completion_rate"])
    )

    c2.metric(
        skill_text("Independent success rate"),
        format_rate(metrics["independent_success_rate"])
    )

    c3, c4 = st.columns(2)

    c3.metric(
        skill_text("Hint dependency"),
        format_rate(metrics["hint_dependency"])
    )

    c4.metric(
        skill_text("Error recovery rate"),
        format_rate(metrics["error_recovery_rate"])
    )

    st.divider()

    c5, c6, c7 = st.columns(3)

    c5.metric(
        skill_text("Attempted tasks"),
        metrics["attempted_tasks"]
    )

    c6.metric(
        skill_text("Completed tasks"),
        metrics["completed_tasks"]
    )

    c7.metric(
        skill_text("Independent solutions"),
        metrics["independent_successes"]
    )

    with st.expander(
        skill_text("How are these indicators calculated?")
    ):

        st.markdown(skill_text('- **Completion rate:** completed tasks / attempted tasks.\n- **Independent success rate:** first-attempt correct\n  solutions without recorded hints / completed tasks.\n- **Hint dependency:** tasks with recorded hints /\n  attempted tasks.\n- **Error recovery rate:** tasks solved after an error /\n  tasks with at least one error.\n- **N/A:** insufficient data to calculate the indicator.'))

    st.caption(
        skill_text(
            "These indicators describe recorded learning "
            "behaviour, not general physics ability."
        )
    )
