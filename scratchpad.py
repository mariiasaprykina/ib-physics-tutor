from pathlib import Path
import json
import streamlit as st
import streamlit.components.v1 as components

BOARD_DIR = Path(__file__).resolve().parent / "whiteboard"


def show_scratchpad(height=750, board_id="default"):

    html = (BOARD_DIR / "index.html").read_text(
        encoding="utf-8"
    )

    css = (BOARD_DIR / "style.css").read_text(
        encoding="utf-8"
    )

    js = (BOARD_DIR / "board.js").read_text(
        encoding="utf-8"
    )

    user_id = st.session_state.get("user_id", "guest")

    storage_key = json.dumps(
        f"sciencehub:{user_id}:{board_id}"
    ).replace("<", "\\u003c")

    html = html.replace(
        "</head>",
        f"<style>{css}</style></head>"
    )

    html = html.replace(
        "</body>",
        f"""
        <script>
            window.BOARD_KEY = {storage_key};
        </script>
        <script>{js}</script>
        </body>
        """
    )

    components.html(
        html,
        height=height,
        scrolling=True
    )