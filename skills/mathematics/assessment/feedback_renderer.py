import streamlit as st

from skills.translations import skill_text

from skills.mathematics.assessment.feedback import (
    get_recommendations,
)

from skills.mathematics.assessment.result_renderer import (
    COMPETENCY_LABELS,
)


def render_recommendations(result):

    st.divider()

    st.subheader(
        skill_text("Your next learning steps")
    )

    recommendations = get_recommendations(result)

    if not recommendations:

        st.success(
            skill_text(
                "You achieved full marks in all "
                "assessed competencies."
            )
        )

        st.write(
            skill_text(
                "Try a different investigation to check "
                "whether you can transfer your knowledge."
            )
        )

        return

    for item in recommendations:

        with st.container(border=True):

            competency = COMPETENCY_LABELS.get(
                item["competency"],
                item["competency"]
            )

            st.markdown(
                "**" + skill_text(competency) + "**"
            )

            st.caption(
                skill_text(
                    "Score: {score}/{maximum}",
                    score=item["score"],
                    maximum=item["maximum"]
                )
            )

            if item["priority"] == "high":

                st.warning(
                    skill_text("High revision priority")
                )

            st.write(
                skill_text(item["message"])
            )

            st.caption(
                skill_text("Recommended skills:")
                + " "
                + ", ".join(item["skills"])
            )
