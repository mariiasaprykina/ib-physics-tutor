import streamlit as st

from skills.translations import skill_text


LEVEL_NAMES = {
    1: "Minimal guidance",
    2: "Conceptual guidance",
    3: "Structured scaffolding",
    4: "Intensive scaffolding"
}


def render_support_indicator(level):

    if level not in LEVEL_NAMES:
        return

    st.caption(
        skill_text("Current support level")
    )

    columns = st.columns(4)

    for number, column in enumerate(columns, 1):

        active = number == level

        background = (
            "#202420" if active else "#E9EDE5"
        )

        color = (
            "#C6F432" if active else "#697265"
        )

        with column:

            st.html(f"""
                <div style="
                    background:{background};
                    color:{color};
                    border-radius:8px;
                    padding:12px;
                    text-align:center;
                    font-weight:700;
                    font-size:20px;
                ">
                    {number}
                </div>
            """)

    st.caption(
        skill_text(LEVEL_NAMES[level])
    )
