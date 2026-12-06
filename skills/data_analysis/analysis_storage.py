from copy import deepcopy
from datetime import datetime, timezone

import streamlit as st


def get_storage_key():

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    return f"saved_graph_analyses_{user_id}"


def save_graph_analysis(
    investigation_id,
    analysis
):

    storage_key = get_storage_key()

    records = st.session_state.get(
        storage_key, {}
    ).copy()

    records[investigation_id] = {
        **deepcopy(analysis),
        "investigation_id": investigation_id,
        "saved_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "version": "1.0"
    }

    st.session_state[storage_key] = records

    return deepcopy(
        records[investigation_id]
    )


def get_graph_analysis(investigation_id):

    records = st.session_state.get(
        get_storage_key(), {}
    )

    return deepcopy(
        records.get(investigation_id)
    )


def clear_graph_analysis(investigation_id):

    storage_key = get_storage_key()

    records = st.session_state.get(
        storage_key, {}
    ).copy()

    records.pop(investigation_id, None)

    st.session_state[storage_key] = records
