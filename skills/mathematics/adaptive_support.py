import streamlit as st

from skills.inquiry.tutor.support_service import (
    prepare_adaptive_support,
)

from skills.inquiry.tutor.support_state import (
    get_support_state,
    register_learning_event,
)

from skills.mathematics.prerequisites import (
    get_prerequisites,
)


SKILL_ID = "T3.27"
DEFAULT_SUPPORT_LEVEL = 2


def record_mathematics_event(
    session_id,
    task_id,
    stage,
    attempt_number,
    is_correct,
    hint_used=False,
):

    user_id = st.session_state.get("user_id")

    if not user_id:
        return None

    if not is_correct:
        event = "difficulty"

    elif hint_used or attempt_number > 1:
        event = "neutral"

    else:
        event = "success"

    event_id = (
        f"mathematics:{session_id}:"
        f"{task_id}:{stage}:{attempt_number}"
    )

    profile = prepare_adaptive_support(SKILL_ID)

    if st.session_state.get("user_id") != user_id:
        return None

    return register_learning_event(
        skill_id=SKILL_ID,
        event=event,
        event_id=event_id,
        initial_level=profile["support_level"],
    )


def get_default_support(stage):

    return {
        "level": DEFAULT_SUPPORT_LEVEL,
        "reason": "Standard learning support",
        "personalised": False,
        "prerequisites": get_prerequisites(
            SKILL_ID, stage
        ),
    }


def get_mathematics_support(stage):

    user_id = st.session_state.get("user_id")

    if not user_id:
        return get_default_support(stage)

    profile = prepare_adaptive_support(SKILL_ID)

    if st.session_state.get("user_id") != user_id:
        return get_default_support(stage)

    state = get_support_state(
        SKILL_ID,
        initial_level=profile["support_level"],
    )

    return {
        "level": state.level,
        "reason": state.reason,
        "personalised": True,
        "prerequisites": get_prerequisites(
            SKILL_ID, stage
        ),
    }
