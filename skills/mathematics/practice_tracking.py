import uuid
import time
import json
import streamlit as st

from skills.progress.repository import (
    get_learning_session_id,
    save_skill_attempt,
)


CONTENT_VERSION = "1.0"


def start_stage(key, stage):

    prefix = f"{key}_tracking_{stage}"

    st.session_state.setdefault(
        f"{prefix}_started",
        time.monotonic()
    )

    st.session_state.setdefault(
        f"{prefix}_attempts", 0
    )

    st.session_state.setdefault(
        f"{prefix}_hint_used", False
    )


def mark_hint_used(key, stage):

    start_stage(key, stage)

    st.session_state[
        f"{key}_tracking_{stage}_hint_used"
    ] = True


def record_attempt(
    task_id,
    key,
    stage,
    answer,
    is_correct,
):

    start_stage(key, stage)

    prefix = f"{key}_tracking_{stage}"

    attempt_number = (
        st.session_state[f"{prefix}_attempts"] + 1
    )

    hint_used = st.session_state[
        f"{prefix}_hint_used"
    ]

    elapsed_ms = int(
        (
            time.monotonic()
            - st.session_state[f"{prefix}_started"]
        ) * 1000
    )

    run_key = f"{key}_practice_session"

    if run_key not in st.session_state:
        st.session_state[run_key] = str(uuid.uuid4())

    session_id = st.session_state[run_key]

    question_id = (
        f"{task_id}-STAGE-{stage + 1}"
    )

    if not isinstance(answer, str):

        answer = json.dumps(
            answer,
            ensure_ascii=False
        )

    save_skill_attempt(
        session_id=session_id,
        skill_id="T3.27",
        competency_id=f"T3.27.P{stage + 1:02d}",
        activity_type="practice",
        question_id=question_id,
        attempt_number=attempt_number,
        is_correct=is_correct,
        hint_used=hint_used,
        selected_answer=answer,
        response_time_ms=elapsed_ms,
        content_version=CONTENT_VERSION,
    )

    st.session_state[
        f"{prefix}_attempts"
    ] = attempt_number

    st.session_state[
        f"{prefix}_started"
    ] = time.monotonic()

    try:
        from skills.mathematics.adaptive_support import (
            record_mathematics_event
        )

        record_mathematics_event(
            session_id=session_id,
            task_id=task_id,
            stage=stage,
            attempt_number=attempt_number,
            is_correct=is_correct,
            hint_used=hint_used,
        )

    except Exception as error:
        print(
            "Adaptive support error:",
            type(error).__name__
        )

    return {
        "attempt_number": attempt_number,
        "is_correct": is_correct,
        "hint_used": hint_used,
        "response_time_ms": elapsed_ms,
    }
