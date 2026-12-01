from contextlib import contextmanager

import streamlit as st

from math_tools import show_geogebra
from scratchpad import show_scratchpad


TOOLS = {
    "calculator": (
        ":material/calculate:",
        "Calculator"
    ),
    "graph": (
        ":material/show_chart:",
        "GeoGebra"
    ),
    "whiteboard": (
        ":material/edit_note:",
        "Whiteboard"
    )
}


@contextmanager
def learning_workspace(
    page,
    board_id=None,
    allow_simulations=False
):

    active_key = f"{page}_active_tool"
    expanded_key = f"{page}_expanded_tool"

    if active_key not in st.session_state:
        st.session_state[active_key] = None

    if expanded_key not in st.session_state:
        st.session_state[expanded_key] = False

    def toggle_tool(tool):

        current = st.session_state[active_key]

        st.session_state[active_key] = (
            None if current == tool else tool
        )

        st.session_state[expanded_key] = False

    def close_tool():
        st.session_state[active_key] = None
        st.session_state[expanded_key] = False

    def expand_tool():
        st.session_state[expanded_key] = (
            not st.session_state[expanded_key]
        )

    active = st.session_state[active_key]
    expanded = st.session_state[expanded_key]

    if active:

        if expanded:
            content, panel, rail = st.columns(
                [2, 8, 0.7],
                gap="small"
            )
        else:
            content, panel, rail = st.columns(
                [5, 5, 0.7],
                gap="small"
            )

    else:
        content, rail = st.columns(
            [10, 0.7],
            gap="small"
        )

    with rail:

        for tool, (icon, label) in TOOLS.items():

            st.button(
                icon,
                help=label,
                key=f"{page}_{tool}_button",
                type="primary" if active == tool
                else "secondary",
                width="stretch",
                on_click=toggle_tool,
                args=(tool,)
            )

    if active:

        with panel:

            title, expand, close = st.columns(
                [5, 1, 1]
            )

            with title:
                st.markdown(
                    f"**{TOOLS[active][1]}**"
                )

            with expand:
                st.button(
                    ":material/fullscreen_exit:"
                    if expanded
                    else ":material/fullscreen:",
                    key=f"{page}_expand",
                    help="Resize workspace",
                    on_click=expand_tool
                )

            with close:
                st.button(
                    ":material/close:",
                    key=f"{page}_close",
                    help="Close tool",
                    on_click=close_tool
                )

            if active == "calculator":

                show_geogebra("scientific", 500)

            elif active == "graph":

                show_geogebra("graphing", 600)

            elif active == "whiteboard":

                show_scratchpad(
                    height=850 if expanded else 750,
                    board_id=board_id or page
                )

    with content:
        yield
        