from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

import streamlit as st

from .assessment_config import ASSESSMENT_VERSION

from .assessment_repository import (
    save_graph_attempt,
    save_conceptual_result,
    get_graph_attempts
)


def get_history_key():

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    return f"graph_assessment_history_{user_id}"


def get_assessment_history():

    if st.session_state.get("user_id"):

        return get_graph_attempts()

    return deepcopy(
        st.session_state.get(
            get_history_key(), []
        )
    )


def save_assessment_attempt(
    scenario_id,
    dataset_signature,
    answers,
    results,
    duration_seconds=None
):

    history = get_assessment_history()

    attempt = {

        "attempt_id": str(uuid4()),

        "assessment_version": ASSESSMENT_VERSION,

        "scenario_id": scenario_id,

        "dataset_signature": dataset_signature,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "attempt_number": 1 + max(
            (
                item["attempt_number"]
                for item in history
                if item["scenario_id"] == scenario_id
            ),
            default=0
        ),

        "duration_seconds": duration_seconds,

        "answers": deepcopy(answers),

        "results": deepcopy(results)
    }

    if st.session_state.get("user_id"):

        save_graph_attempt(attempt)

    else:

        history.append(attempt)

        st.session_state[get_history_key()] = history

    return deepcopy(attempt)


def attach_conceptual_assessment(
    attempt_id,
    assessment
):

    history = get_assessment_history()

    for attempt in history:

        if attempt["attempt_id"] != attempt_id:
            continue

        assessed_at = datetime.now(
            timezone.utc
        ).isoformat()

        attempt["conceptual_assessment"] = (
            deepcopy(assessment)
        )

        attempt["conceptual_assessed_at"] = assessed_at

        if st.session_state.get("user_id"):

            save_conceptual_result(
                attempt_id,
                assessment,
                assessed_at
            )

        else:

            st.session_state[get_history_key()] = history

        return deepcopy(attempt)

    raise ValueError("Assessment attempt not found.")
