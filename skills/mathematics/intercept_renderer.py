from skills.data_analysis.graph_localization import localize_figure
from skills.translations import skill_text

import streamlit as st

from skills.mathematics.intercept import (
    get_intercept_question,
    evaluate_intercept,
)

from skills.mathematics.hints import (
    render_tracked_hint,
)

from skills.data_analysis.transformations import (
    transform_dataset,
)

from skills.data_analysis.regression import (
    linear_regression,
)

from skills.data_analysis.plotting import (
    create_experimental_plot,
    PlotLine,
)


def render_intercept_stage(
    task,
    dataset,
    key,
    advance,
    track_answer,
    transforms
):

    pair = st.session_state[
        f"{key}_accepted_pair"
    ]

    transformed = transform_dataset(
        dataset,
        transforms[pair[0]],
        transforms[pair[1]]
    )

    fit = linear_regression(transformed)

    line = PlotLine(
        slope=fit.slope,
        intercept=fit.intercept,
        label="Best-fit line"
    )

    figure = create_experimental_plot(
        transformed,
        lines=[line],
        show_error_bars=False,
        show_origin=True
    )

    st.plotly_chart(
        localize_figure(figure),
        use_container_width=True,
        key=f"{key}_intercept_graph"
    )

    st.metric(
        skill_text("Experimental intercept"),
        f"{fit.intercept:.6g}"
    )

    question = get_intercept_question(
        task["id"]
    )

    answer = st.radio(
        skill_text(question["question"]),
        list(range(len(question["options"]))),
        format_func=lambda i: skill_text(question["options"][i]),
        index=None,
        key=f"{key}_intercept_answer"
    )

    if st.button(
        skill_text("Check interpretation"),
        disabled=answer is None,
        key=f"{key}_check_intercept"
    ):

        correct = evaluate_intercept(
            task["id"], answer
        )

        if not track_answer(
            task, key, 6, answer, correct
        ):
            return

        if correct:

            advance()

        else:

            st.warning(
                skill_text("Compare the linearised physical "
                "equation with Y = mX + c.")
            )

    render_tracked_hint(
        key, 6,
        "Consider the predicted value of the "
        "vertical variable when the horizontal "
        "variable is zero.",
        formula=r"Y=mX+c"
    )

    st.caption(
        skill_text("A difference between the experimental "
        "and theoretical intercept does not "
        "automatically indicate an incorrect model. "
        "Measurement uncertainty and systematic "
        "effects must also be considered.")
    )
