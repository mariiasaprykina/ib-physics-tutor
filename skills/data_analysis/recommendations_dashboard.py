from skills.translations import skill_text
import streamlit as st

from .recommendations import generate_recommendations


COLORS = {
    4: "#FFE4C7",
    3: "#E6DCFA",
    2: "#DCECFB",
    1: "#F0F0EE"
}


def render_recommendations(profile):

    st.markdown(
        '<div style="background:#171717;'
        'padding:25px;border-radius:20px;">'
        '<div style="color:#C5F542;">'
        'SCIENCEHUB / ADAPTIVE LEARNING'
        '</div>'
        '<h2 style="color:white;margin:0;">'
        'Your next learning steps'
        '</h2></div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Personalized recommendations based "
        "on your assessment results."
    )

    recommendations = generate_recommendations(
        profile
    )

    if not recommendations:

        st.success(
            skill_text("Your assessed skills show strong "
            "recent performance. Try a new "
            "experimental scenario.")
        )

        return

    for item in recommendations:

        background = COLORS[item["priority"]]

        st.markdown(
            f'<div style="background:{background};'
            'padding:20px;border-radius:15px;'
            'color:#171717;margin-top:12px;">'
            f'<small>{item["skill_id"]} — '
            f'{item["status"]}</small>'
            f'<h3>{item["title"]}</h3>'
            f'<p>{item["action"]}</p>'
            f'<b>Recommended mode: '
            f'{item["mode"]}</b></div>',
            unsafe_allow_html=True
        )

        score = item["latest_score"]

        if score is not None:

            st.progress(score / 100)

            st.caption(
                f"Latest assessment: {score:.1f}%"
            )

        else:

            st.caption("Not assessed yet")

    st.caption(
        "Recommendations are formative suggestions "
        "based on assessment performance."
    )
