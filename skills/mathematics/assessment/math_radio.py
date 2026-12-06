from skills.translations import skill_text

import streamlit as st


def math_radio(
    label,
    options,
    *,
    index=None,
    format_func=str,
    key=None,
    **kwargs,
):

    options = list(options)

    st.markdown(f"**{label}**")

    labels = {
        option: chr(65 + i) if i < 26 else str(i + 1)
        for i, option in enumerate(options)
    }

    for option in options:

        left, right = st.columns([1, 9])

        with left:
            st.markdown(f"**{labels[option]}.**")

        with right:
            formatted = format_func(option)

            if formatted.startswith("$") and formatted.endswith("$"):
                st.latex(formatted[1:-1])
            else:
                st.markdown(formatted)

    return st.radio(
        skill_text("Select your answer"),
        options,
        index=index,
        format_func=lambda value: labels[value],
        key=key,
        horizontal=True,
        **kwargs,
    )
