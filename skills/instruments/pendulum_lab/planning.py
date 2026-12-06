from skills.translations import skill_text


from .planning_assessor import assess_investigation_plan

from .planning_history import (
    save_assessment,
    get_latest_assessment
)

from .planning_feedback import render_planning_feedback

from .planning_dashboard import render_planning_progress

import streamlit as st


FIELDS = [
    (
        "research_question",
        "Research question",
        "What relationship do you want to investigate?",
        "Identify the quantities and formulate a measurable question."
    ),
    (
        "hypothesis",
        "Hypothesis",
        "What relationship do you predict? Explain why.",
        "Use a physical model to justify your prediction."
    ),
    (
        "independent_variable",
        "Independent variable",
        "What quantity will you deliberately change?",
        "Consider which quantity you can systematically vary."
    ),
    (
        "dependent_variable",
        "Dependent variable",
        "What quantity will you measure or calculate?",
        "Consider the observable response of the system."
    ),
    (
        "controlled_variables",
        "Controlled variables",
        "What quantities must remain constant and why?",
        "Identify factors that could influence the result."
    ),
    (
        "methodology",
        "Experimental methodology",
        "Describe your experimental procedure.",
        "Include the measurement range, repetitions and data collection."
    ),
    (
        "uncertainties",
        "Measurement uncertainties",
        "How will you estimate measurement uncertainties?",
        "Consider instrument resolution and repeated measurements."
    )
]


def render_planning():

    st.header(skill_text("Investigation Planning"))

    st.caption(
        skill_text("Design your investigation before collecting data.")
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    storage_key = f"pendulum_plan_{user_id}"

    if storage_key not in st.session_state:
        st.session_state[storage_key] = {}

    plan = st.session_state[storage_key]

    mode = st.radio(
        skill_text("Investigation mode"),
        [
            "Guided investigation",
            "Independent investigation"
        ], format_func=skill_text,
        key=f"pendulum_planning_mode_{user_id}"
    )

    completed = sum(
        bool(plan.get(field[0], "").strip())
        for field in FIELDS
    )

    st.progress(completed / len(FIELDS))

    st.caption(
        skill_text(
            "Saved planning sections: {completed}/{total}",
            completed=completed,
            total=len(FIELDS)
        )
    )

    answers = {}

    for index, field in enumerate(FIELDS, 1):

        field_id, title, question, hint = field

        st.subheader(f"{index}. {skill_text(title)}")

        st.write(skill_text(question))

        if mode == "Guided investigation":

            with st.expander(skill_text("Need a hint?")):
                st.write(skill_text(hint))

        answers[field_id] = st.text_area(
            skill_text(title),
            value=plan.get(field_id, ""),
            height=130,
            key=f"pendulum_plan_{user_id}_{field_id}",
            label_visibility="collapsed"
        )

    if st.button(
        skill_text("Save investigation plan"),
        type="primary",
        key=f"save_pendulum_plan_{user_id}"
    ):

        st.session_state[storage_key] = answers

        missing = [
            field[1]
            for field in FIELDS
            if not answers[field[0]].strip()
        ]

        if missing:

            st.warning(
                skill_text(
                    "Draft saved. Complete the remaining sections: {sections}",
                    sections=", ".join(skill_text(item) for item in missing)
                )
            )

        else:

            st.success(
                skill_text("Investigation plan saved. "
                "You can proceed to the experiment.")
            )

        st.rerun()

    st.divider()

    st.caption(
        skill_text("Completion indicates that an answer has "
        "been provided, not that it is scientifically correct.")
    )


    st.divider()

    st.subheader(skill_text("AI-assisted assessment"))

    st.caption(
        skill_text("Receive feedback and improve your "
        "investigation independently.")
    )

    if st.button(
        skill_text("Assess my investigation plan"),
        type="primary",
        key=f"assess_pendulum_plan_{user_id}"
    ):

        try:

            with st.spinner(
                skill_text("Assessing your investigation...")
            ):

                assessment = assess_investigation_plan(
                    answers
                )

                save_assessment(
                    answers,
                    assessment,
                    mode
                )

                st.session_state[storage_key] = (
                    answers.copy()
                )

            st.success(skill_text("Assessment completed."))

        except ValueError as exc:

            st.warning(str(exc))

        except Exception:

            st.error(
                skill_text("Assessment unavailable. "
                "Please try again later.")
            )

    feedback_tab, progress_tab = st.tabs([
        skill_text("AI Feedback"),
        skill_text("Learning Progress")
    ])

    with feedback_tab:

        latest = get_latest_assessment()

        if latest and latest["student_plan"] != answers:

            st.caption(
                skill_text("Feedback refers to your previous "
                "submission. Reassess after revision.")
            )

        render_planning_feedback(latest)

    with progress_tab:

        render_planning_progress()
