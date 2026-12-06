from skills.translations import skill_text
import streamlit as st

from .assessment_dashboard import (
    render_assessment_results
)

from .conceptual_dashboard import (
    render_conceptual_results
)


def render_assessment_history(history):

    st.header("Assessment History")

    st.caption(
        "Review your previous research assessments."
    )

    if not history:

        st.info(skill_text("No completed assessments yet."))
        return

    for attempt in reversed(history):

        title = (
            f'{attempt["scenario_id"]} — '
            f'Attempt {attempt["attempt_number"]}'
        )

        with st.expander(title):

            st.caption(
                attempt.get("created_at", "")[:10]
            )

            duration = attempt.get(
                "duration_seconds"
            )

            if duration is not None:

                st.metric(
                    "Elapsed time",
                    f"{duration / 60:.1f} min"
                )

            render_assessment_results(
                attempt["results"]
            )

            conceptual = attempt.get(
                "conceptual_assessment"
            )

            if conceptual:

                render_conceptual_results(
                    conceptual
                )

            else:

                st.info(
                    skill_text("Conceptual assessment "
                    "has not been completed.")
                )

            st.subheader("Submitted answers")

            answers = attempt.get("answers", {})

            for field in [
                "independent_variable",
                "dependent_variable",
                "x_transformation",
                "y_transformation",
                "gradient",
                "intercept",
                "gradient_uncertainty",
                "units",
                "interpretation",
                "conclusion"
            ]:

                value = answers.get(field)

                st.markdown(
                    "**" +
                    field.replace("_", " ").title()
                    + "**"
                )

                st.text(
                    str(value)
                    if value is not None
                    else "Not submitted"
                )
