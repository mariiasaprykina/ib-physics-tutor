from skills.translations import skill_text
from skills.data_analysis.graph_localization import localize_figure
from .assessment_history import attach_conceptual_assessment
from .conceptual_assessor import assess_conceptual_reasoning
from .conceptual_dashboard import render_conceptual_results
import time
import streamlit as st

from .assessment_tasks import get_assessment_task
from .assessment_evaluator import evaluate_graph_submission
from .assessment_history import save_assessment_attempt
from .assessment_dashboard import render_assessment_results

from .examples import get_example
from .dataset_signature import dataset_signature

from .transformations import (
    Transformation,
    transform_dataset
)

from .manual_workspace import render_manual_workspace
from .plotting import create_experimental_plot


def render_graph_assessment():

    task = get_assessment_task(
        "GA-PENDULUM-01"
    )

    dataset = get_example(
        task["dataset_name"]
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = f"graph_assessment_{user_id}"

    if f"{key}_start" not in st.session_state:

        st.session_state[f"{key}_start"] = (
            time.monotonic()
        )

    st.title("Graph Analysis Assessment")

    st.caption(
        "Independent assessment | "
        "Feedback after submission"
    )

    st.info(task["research_question"])

    st.caption("Synthetic educational dataset")

    st.dataframe(
        dataset.to_records(),
        use_container_width=True
    )

    st.subheader("1. Identify variables")

    options = task["variables"]["options"]

    c1, c2 = st.columns(2)

    independent = c1.selectbox(
        "Independent variable",
        options,
        index=None,
        key=f"{key}_independent"
    )

    dependent = c2.selectbox(
        "Dependent variable",
        options,
        index=None,
        key=f"{key}_dependent"
    )

    st.subheader("2. Transform your data")

    transformations = list(Transformation)

    c1, c2 = st.columns(2)

    x_transform = c1.selectbox(
        "X-axis transformation",
        transformations,
        format_func=lambda item: (
            item.value.replace("_", " ").title()
        ),
        key=f"{key}_x"
    )

    y_transform = c2.selectbox(
        "Y-axis transformation",
        transformations,
        format_func=lambda item: (
            item.value.replace("_", " ").title()
        ),
        key=f"{key}_y"
    )

    try:

        data = transform_dataset(
            dataset,
            x_transform=x_transform,
            y_transform=y_transform
        )

    except ValueError as exc:

        st.warning(str(exc))
        return

    st.subheader("3. Construct your graph")

    lines, values = render_manual_workspace(
        data
    )

    figure = create_experimental_plot(
        data,
        lines=lines,
        show_error_bars=True,
        show_uncertainty_rectangles=True
    )

    st.plotly_chart(
        localize_figure(figure),
        use_container_width=True
    )

    st.subheader("4. Perform calculations")

    c1, c2 = st.columns(2)

    gradient = c1.number_input(
        "Calculated gradient",
        value=None,
        format="%.8g",
        key=f"{key}_gradient"
    )

    intercept = c2.number_input(
        "Calculated intercept",
        value=None,
        format="%.8g",
        key=f"{key}_intercept"
    )

    uncertainty = st.number_input(
        "Gradient uncertainty",
        value=None,
        min_value=0.0,
        format="%.8g",
        key=f"{key}_uncertainty"
    )

    units = st.text_input(
        "Units of the gradient",
        key=f"{key}_units"
    )

    st.subheader("5. Interpret your results")

    interpretation = st.text_area(
        task["interpretation_question"],
        key=f"{key}_interpretation"
    )

    conclusion = st.text_area(
        task["conclusion_question"],
        key=f"{key}_conclusion"
    )

    if st.button(
        "Submit assessment",
        type="primary",
        key=f"{key}_submit"
    ):

        answers = {
            "independent_variable": independent,
            "dependent_variable": dependent,
            "x_transformation": x_transform.value,
            "y_transformation": y_transform.value,
            "gradient": gradient,
            "intercept": intercept,
            "gradient_uncertainty": uncertainty,
            "units": units,
            "interpretation": interpretation,
            "conclusion": conclusion,
            "lines": values
        }

        try:

            results = evaluate_graph_submission(
                task,
                data,
                x_transform,
                y_transform,
                answers,
                values
            )

            duration = (
                time.monotonic()
                - st.session_state[f"{key}_start"]
            )

            attempt = save_assessment_attempt(
                scenario_id=task["scenario_id"],
                dataset_signature=dataset_signature(
                    dataset
                ),
                answers=answers,
                results=results,
                duration_seconds=duration
            )

            st.session_state[f"{key}_result"] = (
                attempt
            )

            st.session_state[f"{key}_start"] = (
                time.monotonic()
            )

        except ValueError as exc:

            st.warning(str(exc))

    attempt = st.session_state.get(
        f"{key}_result"
    )

    if attempt:

        st.divider()

        st.caption(
            "Results of the last submitted attempt."
        )

        render_assessment_results(
            attempt["results"]
        )


        st.divider()

        st.subheader("Conceptual assessment")

        ai_key = (
            f"conceptual_assessment_{user_id}_"
            f'{attempt["attempt_id"]}'
        )

        if st.button(
            "Evaluate scientific reasoning",
            key=f"{ai_key}_button"
        ):

            try:

                submitted = attempt["answers"]

                submitted_data = transform_dataset(
                    dataset,
                    x_transform=Transformation(
                        submitted["x_transformation"]
                    ),
                    y_transform=Transformation(
                        submitted["y_transformation"]
                    )
                )

                with st.spinner(
                    "Evaluating scientific reasoning..."
                ):

                    assessment = assess_conceptual_reasoning(
                        scenario_id=attempt["scenario_id"],
                        original_dataset=dataset,
                        transformed_dataset=submitted_data,
                        answers=submitted
                    )

                updated_attempt = attach_conceptual_assessment(
                    attempt["attempt_id"],
                    assessment
                )

                st.session_state[f"{key}_result"] = updated_attempt

                st.session_state[ai_key] = assessment

            except Exception:

                st.error(
                    skill_text("AI assessment is temporarily unavailable. "
                    "Your mathematical results remain saved.")
                )

        conceptual_result = st.session_state.get(ai_key)

        if conceptual_result:

            render_conceptual_results(
                conceptual_result
            )
