from skills.translations import skill_text

import streamlit as st
import json


EVALUATION_FIELDS = [
    (
        "relationship",
        "Experimental relationship",
        "Describe the relationship observed in your data.",
        "Consider the shape of the original and transformed graphs."
    ),
    (
        "hypothesis",
        "Evaluation of hypothesis",
        "Do your results support your original hypothesis?",
        "Use experimental evidence rather than only theoretical reasoning."
    ),
    (
        "physical_interpretation",
        "Physical interpretation",
        "Explain the physical meaning of your gradient.",
        "Compare your graph equation with the physical model."
    ),
    (
        "uncertainty",
        "Uncertainty analysis",
        "How do uncertainties affect your conclusion?",
        "Consider error bars, gradient uncertainty and measurement variability."
    ),
    (
        "reference_comparison",
        "Comparison with reference value",
        "Compare your experimental result with the reference value.",
        "Consider whether the difference is significant relative to uncertainty."
    ),
    (
        "limitations",
        "Experimental limitations",
        "Identify important limitations of your investigation.",
        "Distinguish random variation from systematic effects."
    ),
    (
        "improvements",
        "Proposed improvements",
        "Suggest specific improvements and justify them.",
        "Connect every improvement to an identified limitation."
    ),
    (
        "conclusion",
        "Scientific conclusion",
        "Write an evidence-based conclusion.",
        "Answer the research question using your experimental results."
    )
]


def render_evaluation():

    st.header(skill_text("Conclusion & Evaluation"))

    st.caption(
        skill_text("Interpret your experimental results "
        "and critically evaluate your investigation.")
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = f"pendulum_evaluation_{user_id}"

    saved = st.session_state.get(key, {})

    records = st.session_state.get(
        f"pendulum_records_{user_id}", []
    )

    if not records:
        st.warning(
            skill_text("Collect experimental data before "
            "drawing scientific conclusions.")
        )
        return

    lengths = {
        measurement.length
        for measurement in records
    }

    c1, c2 = st.columns(2)

    c1.metric(skill_text("Measurements"), len(records))
    c2.metric(skill_text("Different lengths"), len(lengths))

    if len(lengths) < 2:
        st.warning(
            skill_text("Collect data for at least two "
            "different lengths before evaluating "
            "the experimental relationship.")
        )
        return

    mode = st.radio(
        skill_text("Evaluation mode"),
        ["Guided", "Independent"], format_func=skill_text,
        key=f"evaluation_mode_{user_id}"
    )

    answers = {}

    for index, field in enumerate(
        EVALUATION_FIELDS, 1
    ):

        field_id, title, question, hint = field

        st.subheader(f"{index}. {skill_text(title)}")

        st.write(skill_text(question))

        if mode == "Guided":

            with st.expander(skill_text("Need a hint?")):
                st.write(skill_text(hint))

        answers[field_id] = st.text_area(
            skill_text(title),
            value=saved.get(field_id, ""),
            height=130,
            key=f"pendulum_eval_{user_id}_{field_id}",
            label_visibility="collapsed"
        )

    completed = sum(
        bool(answer.strip())
        for answer in answers.values()
    )

    st.progress(
        completed / len(EVALUATION_FIELDS)
    )

    st.caption(
        skill_text(
            "Completed sections: {completed}/{total}",
            completed=completed,
            total=len(EVALUATION_FIELDS)
        )
    )

    if st.button(
        skill_text("Save evaluation"),
        type="primary",
        key=f"save_evaluation_{user_id}"
    ):

        st.session_state[key] = answers.copy()

        st.success(skill_text("Evaluation saved."))

    st.download_button(
        skill_text("Download evaluation"),
        data=json.dumps(
            answers,
            ensure_ascii=False,
            indent=2
        ),
        file_name="pendulum_evaluation.json",
        mime="application/json",
        key=f"download_evaluation_{user_id}"
    )

    st.caption(
        skill_text("Completion does not indicate "
        "scientific correctness.")
    )
