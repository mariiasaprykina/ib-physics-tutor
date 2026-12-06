from copy import deepcopy
import streamlit as st

from .dataset import ExperimentalDataset


def _storage_key():

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    return f"experimental_dataset_{user_id}"


def transfer_dataset(
    dataset: ExperimentalDataset,
    source: str,
    metadata=None
):

    if len(dataset) < 2:
        raise ValueError(
            "At least two measurements are required."
        )

    st.session_state[_storage_key()] = {
        "dataset": deepcopy(dataset),
        "source": source,
        "metadata": deepcopy(metadata or {})
    }


def get_transferred_dataset():

    return st.session_state.get(
        _storage_key()
    )


def has_transferred_dataset():

    return get_transferred_dataset() is not None


def clear_transferred_dataset():

    st.session_state.pop(
        _storage_key(),
        None
    )
