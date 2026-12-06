from skills.translations import skill_text

from skills.mathematics.assessment.math_radio import math_radio

from skills.mathematics.assessment.latex_formatter import format_math_option

from skills.mathematics.assessment.result_renderer import render_result

from time import monotonic
import uuid
import streamlit as st

from skills.mathematics.assessment.bank import (
    get_assessment_tasks,
    build_assessment_dataset,
)

from skills.mathematics.assessment.evaluator import (
    TRANSFORMS,
    evaluate_assessment,
)

from skills.mathematics.assessment.options import (
    STAGES,
    UNIT_OPTIONS,
    GRADIENT_OPTIONS,
    INTERCEPT_OPTIONS,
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


def render_linearisation_assessment():

    st.subheader(skill_text("Graph linearisation assessment"))

    st.caption(
        skill_text("Independent assessment · 15 marks · "
        "Author-created tasks")
    )

    level = st.session_state.get(
        "physics_level", "SL"
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    tasks = get_assessment_tasks(level)

    if not tasks:
        st.info(skill_text("No assessment tasks available."))
        return

    root = f"lin_assessment_{user_id}_{level}"

    state_key = f"{root}_state"

    if state_key not in st.session_state:

        task_map = {
            task["id"]: task
            for task in tasks
        }

        task_id = st.selectbox(
            skill_text("Select assessment"),
            list(task_map),
            format_func=lambda value:
                skill_text(skill_text(task_map[value]["title"])),
            key=f"{root}_selection",
        )

        st.info(
            skill_text("Complete all seven questions independently. "
            "Feedback will be available after submission.")
        )

        if st.button(
            skill_text("Start assessment"),
            key=f"{root}_start",
        ):

            st.session_state[state_key] = {
                "run_id": str(uuid.uuid4()),
                "task_id": task_id,
                "stage": 0,
                "answers": {},
                "completed": False,
                "started_at": monotonic(),
            }

            st.rerun()

        return

    state = st.session_state[state_key]

    task = next(
        task for task in tasks
        if task["id"] == state["task_id"]
    )

    stage = state["stage"]

    key = f"{root}_{state['run_id']}"

    if state["completed"]:

        result = evaluate_assessment(
            task,
            state["answers"],
        )

        render_result(result)

        from skills.mathematics.assessment.save_status import (
            render_assessment_save_status
        )

        render_assessment_save_status(
            state=state,
            task=task,
            result=result,
            level=level,
            key=f"linearisation_{state['run_id']}"
        )

        from skills.mathematics.assessment.feedback_renderer import (
            render_recommendations
        )

        render_recommendations(result)

        if st.button(
            skill_text("Return to assessment selection"),
            key=f"{key}_finish",
        ):

            del st.session_state[state_key]
            st.rerun()

        return

    st.markdown("### " + skill_text(task["title"]))

    st.write(skill_text(task["description"]))

    st.progress(stage / len(STAGES))

    st.caption(
        skill_text("Question {current} of {total}", current=stage + 1, total=len(STAGES))
    )

    st.markdown(
        "#### " + skill_text(STAGES[stage])
    )

    dataset = build_assessment_dataset(task)

    with st.expander(skill_text("Experimental measurements")):

        st.dataframe({
            f"{task['x']['symbol']} ({task['x']['unit']})":
                dataset.get_x(),

            f"{task['y']['symbol']} ({task['y']['unit']})":
                dataset.get_y(),
        })

    if stage <= 2:

        st.plotly_chart(
            create_experimental_plot(
                dataset,
                show_error_bars=False,
            ),
            use_container_width=True,
            key=f"{key}_original",
        )

    else:

        pair = task["preferred_pair"]

        transformed = transform_dataset(
            dataset,
            TRANSFORMS[pair[0]],
            TRANSFORMS[pair[1]],
        )

        fit = linear_regression(transformed)

        st.caption(
            skill_text("Use the following standard representation "
            "for the remaining questions.")
        )

        st.write(
            skill_text("Horizontal axis: {value}", value=skill_text(pair[0]))
        )

        st.write(
            skill_text("Vertical axis: {value}", value=skill_text(pair[1]))
        )

        line = PlotLine(
            slope=fit.slope,
            intercept=fit.intercept,
            label="Best-fit line",
        )

        st.plotly_chart(
            create_experimental_plot(
                transformed,
                lines=[line],
                show_error_bars=False,
            ),
            use_container_width=True,
            key=f"{key}_transformed",
        )

        st.metric(
            skill_text("Experimental gradient"),
            f"{fit.slope:.8g}",
        )

        st.metric(
            skill_text("Experimental intercept"),
            f"{fit.intercept:.6g}",
        )

    answer, ready = render_question(
        task, stage, key
    )

    label = (
        "Finish assessment"
        if stage == len(STAGES) - 1
        else "Submit and continue"
    )

    if st.button(
        skill_text(label),
        key=f"{key}_submit_{stage}",
        disabled=not ready,
    ):

        state["answers"].update(answer)

        state["stage"] += 1

        if state["stage"] == len(STAGES):

            state["completed"] = True

            if "started_at" in state:

                state["duration_ms"] = int(
                    (monotonic() - state["started_at"])
                    * 1000
                )

        st.rerun()


def render_question(task, stage, key):

    if stage == 0:

        independent = st.radio(
            skill_text("Independent variable"),
            task["variable_options"], format_func=skill_text,
            index=None,
            key=f"{key}_independent",
        )

        dependent = st.radio(
            skill_text("Dependent variable"),
            task["variable_options"], format_func=skill_text,
            index=None,
            key=f"{key}_dependent",
        )

        return {
            "independent": independent,
            "dependent": dependent,
        }, (
            independent is not None
            and dependent is not None
        )

    if stage == 1:

        controlled = st.multiselect(
            skill_text("Select all controlled variables"),
            task["variable_options"], format_func=skill_text,
            key=f"{key}_controlled",
        )

        return {
            "controlled": controlled
        }, True

    if stage == 2:

        st.latex(task["model"])

        left, right = st.columns(2)

        with left:

            x = st.selectbox(
                skill_text("Horizontal axis transformation"),
                list(TRANSFORMS), format_func=skill_text,
                index=None,
                key=f"{key}_x_transform",
            )

        with right:

            y = st.selectbox(
                skill_text("Vertical axis transformation"),
                list(TRANSFORMS), format_func=skill_text,
                index=None,
                key=f"{key}_y_transform",
            )

        return {
            "pair": [x, y]
        }, x is not None and y is not None

    if stage == 3:

        x_unit = st.selectbox(
            skill_text("Unit of the transformed horizontal axis"),
            UNIT_OPTIONS,
            index=None,
            key=f"{key}_x_unit",
        )

        y_unit = st.selectbox(
            skill_text("Unit of the transformed vertical axis"),
            UNIT_OPTIONS,
            index=None,
            key=f"{key}_y_unit",
        )

        return {
            "x_unit": x_unit,
            "y_unit": y_unit,
        }, (
            x_unit is not None
            and y_unit is not None
        )

    if stage == 4:

        st.latex(task["model"])

        gradient = math_radio(
            "What does the gradient represent?",
            GRADIENT_OPTIONS[task["id"]],
            format_func=format_math_option,
            index=None,
            key=f"{key}_gradient",
        )

        return {
            "gradient": gradient
        }, gradient is not None

    if stage == 5:

        st.latex(task["model"])

        if "radius" in task:

            st.write(
                skill_text("Radius: {value} m", value=task["radius"])
            )

        if "length" in task:

            st.write(
                skill_text("Wire length: {value} m", value=task["length"])
            )

        calculation = st.number_input(
            skill_text("Calculate {quantity} ({unit})", quantity=skill_text(task["parameter"]), unit=task["parameter_unit"]),
            value=None,
            format="%.10g",
            key=f"{key}_calculation",
        )

        return {
            "calculation": calculation
        }, calculation is not None

    if stage == 6:

        intercept = st.radio(
            skill_text("Interpret the theoretical intercept."),
            list(INTERCEPT_OPTIONS),
            format_func=lambda value:
                skill_text(INTERCEPT_OPTIONS[value]),
            index=None,
            key=f"{key}_intercept",
        )

        return {
            "intercept": intercept
        }, intercept is not None

    raise ValueError("Invalid assessment stage")
