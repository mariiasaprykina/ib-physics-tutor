from skills.translations import skill_text

import streamlit as st


COMPETENCY_LABELS = {
    "variables": "Experimental variables",
    "controlled": "Controlled variables",
    "transformation": "Mathematical transformation",
    "units": "Units of transformed variables",
    "gradient": "Gradient interpretation",
    "calculation": "Physical calculation",
    "intercept": "Intercept interpretation"
}


def render_result(result):

    st.success(skill_text("Assessment completed!"))

    total = result["total"]
    maximum = result["max_score"]
    percentage = total / maximum * 100

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("Total score"),
        f"{total:g}/{maximum:g}"
    )

    c2.metric(
        skill_text("Percentage"),
        f"{percentage:.1f}%"
    )

    c3.metric(
        skill_text("Marks lost"),
        f"{maximum - total:g}"
    )

    st.progress(percentage / 100)

    st.markdown(skill_text("### Competency breakdown"))

    for key, score in result["scores"].items():

        possible = result["maximum"][key]

        title = COMPETENCY_LABELS.get(key, key)

        st.markdown("**" + skill_text(title) + "**")

        st.progress(
            score / possible if possible else 0.0
        )

        st.caption(
            skill_text("{score}/{maximum} marks", score=f"{score:g}", maximum=f"{possible:g}")
        )

    st.caption(
        skill_text("ScienceHub independent assessment. "
        "These results are not official IB grades.")
    )
