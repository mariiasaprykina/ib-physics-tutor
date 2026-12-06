from skills.translations import skill_text
import random
import time

from uuid import uuid4

import streamlit as st

from skills.inquiry.exercises.variables_engine import (
    load_variable_tasks,
    evaluate_variables,
    SKILL_FIELDS
)

from skills.progress.repository import (
    save_skill_attempt
)


TITLES = {
    "I1.05": "Independent variables",
    "I1.06": "Dependent variables",
    "I1.07": "Controlled variables"
}

INSTRUCTIONS = {
    "I1.05": "Select the independent variable.",
    "I1.06": "Select the dependent variable.",
    "I1.07": "Select all controlled variables."
}

HINTS = {
    "I1.05": (
        "Which quantity is deliberately changed "
        "by the researcher?"
    ),
    "I1.06": (
        "Which quantity is measured or calculated "
        "to investigate the effect?"
    ),
    "I1.07": (
        "Which conditions should remain constant "
        "to make the comparison meaningful?"
    )
}


def new_session(tasks, previous_id=None):

    available = [
        task for task in tasks
        if task["id"] != previous_id
    ] or tasks

    task = random.choice(available)

    options = task["variables"].copy()
    random.shuffle(options)

    return {
        "session_id": str(uuid4()),
        "task_id": task["id"],
        "options": options,
        "attempts": 0,
        "hint_used": False,
        "solved": False,
        "feedback": None,
        "pending": None,
        "started_at": time.monotonic()
    }


def render_variables_practice(skill_id):

    if skill_id not in SKILL_FIELDS:
        raise ValueError("Unsupported skill")

    user_id = st.session_state.get("user_id")

    if not user_id:
        st.warning(skill_text("Please sign in."))
        return

    tasks = load_variable_tasks()

    records = {
        task["id"]: task
        for task in tasks
    }

    state_key = (
        f"variables_practice_{user_id}_{skill_id}"
    )

    if state_key not in st.session_state:

        st.session_state[state_key] = (
            new_session(tasks)
        )

    state = st.session_state[state_key]

    task = records[state["task_id"]]

    prefix = (
        f"{state_key}_{state['session_id']}"
    )

    st.html(f"""
    <div style="
        background:#202420;
        color:white;
        padding:24px;
        border-radius:16px;
        margin-bottom:20px;
    ">
        <div style="
            color:#C6F432;
            font-size:12px;
            letter-spacing:2px;
        ">
            SCIENCEHUB · {skill_id}
        </div>

        <h3 style="color:white;">
            {TITLES[skill_id]}
        </h3>

        <p style="color:#DCE1D5;">
            Experimental design practice
        </p>
    </div>
    """)

    st.caption(
        f"{task['topic']} · {task['id']}"
    )

    st.subheader(task["title"])

    st.markdown("**Research question**")

    st.info(task["research_question"])

    locked = (
        state["solved"]
        or state["pending"] is not None
    )

    if skill_id == "I1.07":

        answer = st.multiselect(
            INSTRUCTIONS[skill_id],
            options=state["options"],
            key=f"{prefix}_answer",
            disabled=locked
        )

    else:

        answer = st.radio(
            INSTRUCTIONS[skill_id],
            options=state["options"],
            index=None,
            key=f"{prefix}_answer",
            disabled=locked
        )

    c1, c2 = st.columns(2)

    with c1:

        check = st.button(
            "Check answer",
            type="primary",
            key=f"{prefix}_check",
            disabled=locked or answer is None,
            width="stretch"
        )

    with c2:

        hint = st.button(
            "Get a hint",
            key=f"{prefix}_hint",
            disabled=locked,
            width="stretch"
        )

    if hint:

        state["hint_used"] = True

    if state["hint_used"] and not state["solved"]:

        st.info(HINTS[skill_id])

    if check:

        result = evaluate_variables(
            skill_id,
            task,
            answer
        )

        state["pending"] = {
            "result": result,
            "answer": answer,
            "attempt_number": state["attempts"] + 1,
            "hint_used": state["hint_used"],
            "response_time_ms": int(
                (
                    time.monotonic()
                    - state["started_at"]
                ) * 1000
            )
        }

    pending = state["pending"]

    if pending:

        try:

            save_skill_attempt(
                skill_id=skill_id,
                competency_id=skill_id,
                activity_type="practice",
                question_id=task["id"],
                attempt_number=pending["attempt_number"],
                is_correct=pending["result"]["is_correct"],
                hint_used=pending["hint_used"],
                response_time_ms=pending["response_time_ms"],
                selected_answer={
                    "answer": pending["answer"],
                    "expected": pending["result"]["expected"],
                    "task_id": task["id"],
                    "topic": task["topic"]
                },
                content_version=task["version"],
                session_id=state["session_id"]
            )

            # Update adaptive scaffolding
            try:
                from skills.inquiry.tutor.learning_events import (
                    record_quick_check_result
                )

                record_quick_check_result(
                    skill_id=skill_id,
                    question_id=task["id"],
                    session_id=state["session_id"],
                    attempt_number=pending["attempt_number"],
                    is_correct=pending["result"]["is_correct"],
                    hint_used=pending["hint_used"]
                )

            except Exception as adaptive_error:

                print(
                    "Adaptive support update:",
                    type(adaptive_error).__name__
                )

            state["attempts"] = (
                pending["attempt_number"]
            )

            state["feedback"] = pending["result"]

            state["solved"] = (
                pending["result"]["is_correct"]
            )

            state["pending"] = None

            st.rerun()

        except Exception as exc:

            st.error(
                skill_text("Your attempt could not be saved.")
            )

            print(
                "Variables practice:",
                type(exc).__name__
            )

            st.button(
                "Retry saving",
                key=f"{prefix}_retry"
            )

            return

    feedback = state["feedback"]

    if feedback:

        if feedback["is_correct"]:

            st.success(skill_text("Correct!"))

            st.markdown("**Explanation**")

            st.write(task["explanation"])

        else:

            st.warning(
                skill_text("Not quite. Review your selection "
                "and try again.")
            )

            if skill_id == "I1.07":

                st.write(
                    "Correct selections:",
                    len(feedback["correct_selections"])
                )

                st.write(
                    "Missing variables:",
                    len(feedback["missing"])
                )

                st.write(
                    "Incorrect selections:",
                    len(feedback["incorrect"])
                )

    c1, c2 = st.columns(2)

    c1.metric(
        "Attempts",
        state["attempts"]
    )

    c2.metric(
        "Hint used",
        "Yes" if state["hint_used"] else "No"
    )

    if st.button(
        "Next experiment",
        key=f"{prefix}_next",
        disabled=state["pending"] is not None,
        width="stretch"
    ):

        st.session_state[state_key] = (
            new_session(
                tasks,
                previous_id=task["id"]
            )
        )

        st.rerun()

    st.caption(
        "Author-developed practice activity. "
        "Not an official IB examination question."
    )
