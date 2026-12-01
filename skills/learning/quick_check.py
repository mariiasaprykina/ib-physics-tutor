from skills.translations import skill_text
import math

import streamlit as st

from skills.progress.repository import save_skill_attempt

from skills.progress.learning_state import (
    new_question_state,
    restore_question_state
)


def render_quick_check(
    block,
    skill_id,
    saved_rows=None
):

    question_id = block["id"]

    version = block.get(
        "content_version", "1.0"
    )

    user_id = str(
        st.session_state.get("user_id", "")
    )

    key = (
        f"quick_{user_id}_{skill_id}_"
        f"{question_id}_{version}"
    )

    state_key = f"{key}_state"

    if state_key not in st.session_state:

        st.session_state[state_key] = (
            restore_question_state(
                saved_rows or [],
                skill_id,
                question_id,
                version
            )
        )

    state = st.session_state[state_key]

    widget_key = (
        f"{key}_{state['session_id']}"
    )

    st.html("""
        <style>
        [class*="st-key-quick_card_"] {
            background: #F1EAFB;
            border-left: 4px solid #8253AC;
            border-radius: 14px;
            padding: 20px;
        }
        </style>
    """)

    with st.container(
        key=f"quick_card_{skill_id}_{question_id}"
    ):

        st.markdown("#### 🧠 " + skill_text("Quick Check"))

        st.caption(
            block.get(
                "competency",
                skill_text("Check your understanding")
            )
        )

        st.markdown(skill_text(block["content"]))

        if block.get("svg"):

            st.image(
                block["svg"].strip(),
                width="stretch"
            )

        if state["solved"]:

            if state["restored"]:

                st.success(
                    skill_text("Previously completed")
                )

            else:

                st.success(skill_text("Correct!"))

            selected = state["selected_answer"]

            if selected is not None:

                if block["question_type"] == "choice":

                    selected = skill_text(block["options"][int(selected)])

                else:

                    selected = (
                        f"{float(selected):g} "
                        f"{block.get('unit', '')}"
                    )

                st.markdown(
                    f"**{skill_text('Your answer')}:** {selected}"
                )

            st.markdown(skill_text(block["explanation"]))

            st.caption(
                f"{skill_text('Attempts')}: {state['attempts']} · "
                f"{skill_text('Hint used')}: "
                f"{skill_text('Yes' if state['hint_used'] else 'No')}"
            )

            if st.button(
                "↻ " + skill_text("Practise again"),
                key=f"{widget_key}_retry",
                width="stretch"
            ):

                st.session_state[state_key] = (
                    new_question_state()
                )

                st.rerun()

            return

        question_type = block["question_type"]

        previous = state["selected_answer"]

        if question_type == "choice":

            options = block["options"]

            default_index = None

            if (
                isinstance(previous, int)
                and 0 <= previous < len(options)
            ):

                default_index = previous

            answer = st.radio(
                skill_text("Select your answer"),
                options=list(range(len(options))),
                format_func=lambda i: skill_text(options[i]),
                index=default_index,
                key=f"{widget_key}_answer"
            )

        elif question_type == "numeric":

            raw_answer = st.text_input(
                skill_text("Your answer"),
                value=(
                    f"{float(previous):g}"
                    if previous is not None
                    else ""
                ),
                placeholder=skill_text("Enter a number"),
                key=f"{widget_key}_numeric"
            )

            answer = None

            if raw_answer.strip():

                try:

                    number = float(
                        raw_answer.strip().replace(",", ".")
                    )

                    if not math.isfinite(number):
                        raise ValueError()

                    answer = number

                except ValueError:

                    st.warning(
                        skill_text("Please enter a valid number.")
                    )

            if block.get("unit"):

                st.caption(
                    f"{skill_text('Unit')}: {block['unit']}"
                )

        else:

            st.warning(skill_text("Unsupported question type."))
            return

        col1, col2 = st.columns(2)

        with col1:

            check = st.button(
                skill_text("Check answer"),
                key=f"{widget_key}_check",
                type="primary",
                disabled=answer is None,
                width="stretch"
            )

        with col2:

            hint = st.button(
                skill_text("Get a hint"),
                key=f"{widget_key}_hint",
                width="stretch"
            )

        if hint:

            state["hint_used"] = True

        if check:

            attempt_number = state["attempts"] + 1

            if question_type == "choice":

                correct = (
                    answer == block["correct"]
                )

            else:

                correct = math.isclose(
                    float(answer),
                    float(block["correct"]),
                    rel_tol=0,
                    abs_tol=block.get(
                        "tolerance", 0.000001
                    )
                )

            try:

                save_skill_attempt(
                    skill_id=skill_id,
                    competency_id=block["competency_id"],
                    activity_type="learn",
                    question_id=question_id,
                    attempt_number=attempt_number,
                    is_correct=correct,
                    hint_used=state["hint_used"],
                    selected_answer=answer,
                    content_version=version,
                    session_id=state["session_id"]
                )

            except Exception as error:

                st.error(
                    skill_text("Your answer could not be saved. Please try again.")
                )

                print(
                    "Skill attempt save error:",
                    type(error).__name__
                )

                return

            state["attempts"] = attempt_number
            state["feedback"] = correct
            state["solved"] = correct
            state["selected_answer"] = answer
            state["restored"] = False

            st.rerun()

        if state["hint_used"]:

            st.markdown("**💡 " + skill_text("Hint") + "**")

            st.markdown(
                skill_text(block.get("hint", ""))
            )

        if (
            state["feedback"] is False
            and answer == state["selected_answer"]
        ):

            st.error(
                skill_text("Not quite. Review your reasoning and try again.")
            )

        st.caption(
            f"{skill_text('Attempts')}: {state['attempts']} · "
            f"{skill_text('Hint used')}: "
            f"{skill_text('Yes' if state['hint_used'] else 'No')}"
        )
