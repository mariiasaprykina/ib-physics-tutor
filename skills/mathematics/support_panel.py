import streamlit as st

from skills.translations import skill_text

from skills.mathematics.adaptive_support import (
    get_mathematics_support,
)

from skills.inquiry.tutor.support_indicator import (
    render_support_indicator,
)


def render_mathematics_support(stage):

    support = get_mathematics_support(stage)

    level = support["level"]

    render_support_indicator(level)

    if not support.get("personalised", False):

        st.caption(
            skill_text(
                "Standard learning support. "
                "Sign in to enable personalised support."
            )
        )

    if level >= 3:

        with st.container(border=True):

            st.markdown(
                "#### " + skill_text("Recommended review")
            )

            st.write(
                skill_text(
                    "Review these prerequisite skills "
                    "if you need additional support."
                )
            )

            for skill in support["prerequisites"]:

                title = skill_text(skill["title"])

                st.markdown(
                    f"**{skill['skill_id']}** — {title}"
                )

            st.caption(
                skill_text(
                    "Return to the original investigation "
                    "after reviewing the relevant concept."
                )
            )
