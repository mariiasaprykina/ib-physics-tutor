from skills.translations import skill_text
import streamlit as st

from skills.progress.repository import (
    get_skill_attempts,
    get_assessment_sessions
)

from skills.mathematics.assessment.competency_analytics import (
    analyse_competencies
)

from skills.mathematics.assessment.revision import (
    recommend_revision
)


def render_competency_analysis():

    st.subheader("Competency analysis")

    attempts = get_skill_attempts("T3.27")
    sessions = get_assessment_sessions("T3.27")

    competencies = analyse_competencies(
        attempts, sessions
    )

    for competency in competencies:

        st.markdown(
            f"**{competency['title']}**"
        )

        percentage = competency["percentage"]

        if percentage is None:

            st.caption("Not assessed yet")
            continue

        st.progress(percentage / 100)

        st.caption(
            f"{percentage}% · "
            f"{competency['score']:g}/"
            f"{competency['maximum']:g} marks · "
            f"{competency['observations']} observations"
        )

    recommendations = recommend_revision(
        competencies
    )

    st.markdown("### Recommended revision")

    if not recommendations:

        st.info(
            skill_text("No revision priorities identified "
            "from the available assessment results.")
        )

        return

    for recommendation in recommendations:

        with st.expander(
            recommendation["competency"]
            + f" — {recommendation['percentage']}%"
        ):

            st.caption(
                "Revision priority: "
                + recommendation["priority"]
            )

            if recommendation["observations"] < 3:

                st.caption(
                    "Preliminary recommendation: "
                    "limited assessment evidence."
                )

            for skill_id, title in recommendation["skills"]:

                if st.button(
                    f"{skill_id} — {title} →",
                    key=(
                        "revision_"
                        + recommendation["competency_id"]
                        + "_"
                        + skill_id
                    ),
                    use_container_width=True
                ):

                    st.session_state.selected_skill_id = skill_id

                    st.switch_page("pages/skill.py")
