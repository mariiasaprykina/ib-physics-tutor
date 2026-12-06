from .assessment_language import get_assessment_language
from .planning_assessor import PROMPT_VERSION

from datetime import datetime, timezone
from copy import deepcopy
from uuid import uuid4

import streamlit as st


def get_history_key():

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    return f"pendulum_assessment_history_{user_id}"


def get_assessment_history():

    return deepcopy(
        st.session_state.get(
            get_history_key(), []
        )
    )


def save_assessment(plan, assessment, mode):

    history = get_assessment_history()

    record = {

        "assessment_id": str(uuid4()),

        "attempt_number": len(history) + 1,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "investigation_id": "PENDULUM-01",

        "mode": mode,

        "rubric_version": "1.0",

        "prompt_version": PROMPT_VERSION,

        "feedback_language": get_assessment_language(),

        "student_plan": deepcopy(plan),

        "assessment": assessment.to_dict()

    }

    history.append(record)

    st.session_state[
        get_history_key()
    ] = history

    return record


def get_latest_assessment():

    history = get_assessment_history()

    return history[-1] if history else None
