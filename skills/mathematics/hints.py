from skills.translations import skill_text

import streamlit as st

from skills.mathematics.practice_tracking import (
    mark_hint_used,
)


def render_tracked_hint(
    key,
    stage,
    content,
    formula=None,
):

    hint_key = f"{key}_hint_visible_{stage}"

    if st.button(
        skill_text("Show hint"),
        key=f"{key}_hint_button_{stage}",
    ):

        mark_hint_used(key, stage)

        st.session_state[hint_key] = True

    if st.session_state.get(hint_key, False):

        st.info(skill_text(content))

        if formula:

            st.latex(formula)
