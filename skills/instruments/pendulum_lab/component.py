from pathlib import Path
import hashlib

import streamlit as st
import streamlit.components.v1 as components

from .physics import PendulumParameters


FRONTEND = Path(__file__).parent / "frontend"


_pendulum_component = components.declare_component(
    "pendulum_laboratory",
    path=str(FRONTEND)
)


def render_pendulum_component(
    parameters: PendulumParameters,
    key="pendulum_component"
):

    configuration = (
        parameters.length,
        parameters.gravity,
        parameters.initial_angle,
        parameters.mass
    )

    configuration_id = hashlib.sha256(
        repr(configuration).encode()
    ).hexdigest()

    return _pendulum_component(
        length=parameters.length,
        gravity=parameters.gravity,
        initial_angle=parameters.initial_angle,
        mass=parameters.mass,
        configuration_id=configuration_id,
        language=st.session_state.get("ui_language", "en"),
        key=key,
        default=None
    )
