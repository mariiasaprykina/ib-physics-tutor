import streamlit as st

from .conceptual_rubric import CONCEPTUAL_RUBRIC


def render_conceptual_results(assessment):

    st.header("Scientific reasoning")

    st.caption(
        "AI-generated formative assessment. "
        "Results may require teacher verification."
    )

    results = assessment["results"]

    columns = st.columns(len(results))

    for column, result in zip(columns, results):

        title = CONCEPTUAL_RUBRIC[
            result["skill_id"]
        ]["title"]

        column.metric(
            title,
            f'{result["score"]} / '
            f'{result["maximum_score"]}'
        )

    for result in results:

        skill = CONCEPTUAL_RUBRIC[
            result["skill_id"]
        ]

        st.subheader(skill["title"])

        for criterion in result["criteria"]:

            title = (
                criterion["criterion_id"]
                .replace("_", " ")
                .title()
            )

            score = criterion["score"]

            with st.expander(
                f"{title} — {score}/2"
            ):

                st.progress(score / 2)

                if criterion["evidence"]:

                    st.caption("Evidence from your answer")

                    st.text(criterion["evidence"])

                st.write(criterion["feedback"])

                st.info(
                    criterion["guiding_question"]
                )

    st.caption(
        f'Model: {assessment["model"]} | '
        f'Rubric: {assessment["rubric_version"]}'
    )
