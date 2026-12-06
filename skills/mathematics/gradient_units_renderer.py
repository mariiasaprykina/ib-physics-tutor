from skills.translations import skill_text

from skills.mathematics.math_radio import math_radio

import streamlit as st

from skills.mathematics.gradient_units import (
    UNIT_OPTIONS,
    evaluate_gradient_unit,
)

from skills.mathematics.hints import (
    render_tracked_hint,
)


def render_gradient_units_stage(
    task, key, advance, track_answer
):

    pair = st.session_state[
        f"{key}_accepted_pair"
    ]

    st.markdown(
        skill_text("Determine the units of the gradient "
        "for your selected linearisation.")
    )

    c1, c2 = st.columns(2)

    with c1:

        st.caption(skill_text("Horizontal transformation"))
        st.write(skill_text(pair[0]))

    with c2:

        st.caption(skill_text("Vertical transformation"))
        st.write(skill_text(pair[1]))

    answer = math_radio(
        skill_text("Select the gradient units"),
        UNIT_OPTIONS,
        index=None,
        format_func=lambda value: f"${value}$",
        key=f"{key}_gradient_units"
    )

    if st.button(
        skill_text("Check units"),
        key=f"{key}_check_gradient_units",
        disabled=answer is None
    ):

        correct = evaluate_gradient_unit(
            task["id"],
            pair,
            answer
        )

        if not track_answer(
            task, key, 5, answer, correct
        ):
            return

        if correct:

            advance()

        else:

            st.warning(
                skill_text("Consider the units of the transformed "
                "vertical and horizontal variables.")
            )

    render_tracked_hint(
        key, 5,
        "Divide the units of the transformed vertical "
        "variable by the units of the transformed "
        "horizontal variable.",
        formula=r"[m]=\frac{[Y]}{[X]}"
    )
