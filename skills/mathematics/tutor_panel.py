import streamlit as st

from skills.inquiry.tutor.renderer import (
    render_inquiry_tutor,
)

from skills.mathematics.tutor_context import (
    build_mathematics_context,
)

from skills.mathematics.practice_tracking import (
    mark_hint_used,
)


def render_mathematics_tutor(task, stage, key):

    if not st.session_state.get("user_id"):
        return

    visible_key = f"{key}_ai_visible_{stage}"

    if st.button(
        "Get help from AI Tutor",
        key=f"{key}_ai_button_{stage}",
    ):

        mark_hint_used(key, stage)

        st.session_state[visible_key] = True

    if not st.session_state.get(visible_key):
        return

    pair = st.session_state.get(
        f"{key}_accepted_pair"
    )

    context = build_mathematics_context(
        task=task,
        stage=stage,
        accepted_pair=pair,
    )

    context["level"] = st.session_state.get(
        "physics_level", "SL"
    )

    context["previous_attempts"] = (
        st.session_state.get(
            f"{key}_tracking_{stage}_attempts",
            0
        )
    )

    with st.container(border=True):

        st.markdown("### AI Mathematics Tutor")

        st.caption(
            "Personalised guidance for the "
            "current stage of your investigation."
        )

        render_inquiry_tutor(
            skill_id="T3.27",
            context=context,
            instance_id=f"{key}_stage_{stage}",
            draft="",
        )
