import streamlit as st

from skills.inquiry.tutor.dynamic_support import (
    DynamicSupport,
    update_support
)


def get_state_key(skill_id):

    user_id = st.session_state.get("user_id")

    if not user_id:
        raise ValueError("Authentication required")

    return f"dynamic_support_{user_id}_{skill_id}"


def get_support_state(skill_id, initial_level=2):

    key = get_state_key(skill_id)

    if key not in st.session_state:

        st.session_state[key] = DynamicSupport(
            level=initial_level
        )

    return st.session_state[key]


def register_learning_event(
    skill_id,
    event,
    event_id,
    initial_level=2
):

    key = get_state_key(skill_id)

    processed_key = f"{key}_processed"
    history_key = f"{key}_history"

    if processed_key not in st.session_state:
        st.session_state[processed_key] = set()

    if history_key not in st.session_state:
        st.session_state[history_key] = []

    previous = get_support_state(
        skill_id,
        initial_level
    )

    if event_id in st.session_state[processed_key]:
        return previous

    current = update_support(previous, event)

    st.session_state[key] = current

    st.session_state[processed_key].add(event_id)

    st.session_state[history_key].append({
        "event_id": event_id,
        "event": event,
        "previous_level": previous.level,
        "current_level": current.level,
        "reason": current.reason
    })

    return current


def get_support_history(skill_id):

    key = get_state_key(skill_id)

    return list(
        st.session_state.get(f"{key}_history", [])
    )
