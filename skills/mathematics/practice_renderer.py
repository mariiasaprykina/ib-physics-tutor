from skills.translations import skill_text

import streamlit as st

from skills.mathematics.practice_tracking import (
    start_stage,
    record_attempt,
)

from skills.mathematics.hints import (
    render_tracked_hint,
)


def track_answer(task, key, stage, answer, correct):

    try:
        record_attempt(
            task_id=task["id"],
            key=key,
            stage=stage,
            answer=answer,
            is_correct=correct,
        )

    except Exception as error:

        st.error(skill_text("Your attempt could not be saved."))
        print("Practice tracking error:", type(error).__name__)
        return False

    return True



from skills.mathematics.practice_bank import (
    get_practice_tasks,
    build_practice_dataset,
)

from skills.data_analysis.transformations import (
    Transformation,
    transform_dataset,
)

from skills.data_analysis.plotting import (
    create_experimental_plot,
    PlotLine,
)

from skills.data_analysis.regression import (
    linear_regression,
)


TRANSFORMS = {
    "Original": Transformation.IDENTITY,
    "Square": Transformation.SQUARE,
    "Square root": Transformation.SQRT,
    "Reciprocal": Transformation.RECIPROCAL,
    "Inverse square": Transformation.INVERSE_SQUARE,
    "Natural logarithm": Transformation.LN,
}


STAGES = [
    "Identify experimental variables",
    "Identify controlled variables",
    "Choose mathematical transformations",
    "Interpret the gradient",
    "Calculate a physical quantity",
    "Determine gradient units",
    "Interpret the intercept",
]


def render_linearisation_practice():

    st.subheader(skill_text("Practise graph linearisation"))

    level = st.session_state.get("physics_level", "SL")

    tasks = get_practice_tasks(level)

    if not tasks:
        st.info(skill_text("No practice tasks available."))
        return

    task_map = {
        task["id"]: task
        for task in tasks
    }

    task_id = st.selectbox(
        skill_text("Select investigation"),
        list(task_map),
        format_func=lambda value: skill_text(skill_text(task_map[value]["title"])),
        key="t327_practice_task",
    )

    task = task_map[task_id]

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = f"t327_practice_{user_id}_{task_id}"

    stage_key = f"{key}_stage"

    if stage_key not in st.session_state:
        st.session_state[stage_key] = 0

    stage = st.session_state[stage_key]

    dataset = build_practice_dataset(task)

    st.caption(
        skill_text("Author-created practice task · Synthetic data")
    )

    st.markdown("### " + skill_text(task["title"]))
    st.markdown(skill_text(task["description"]))

    st.progress(stage / len(STAGES))

    st.caption(
        skill_text("Completed stages: {current}/{total}", current=stage, total=len(STAGES))
    )

    with st.expander(skill_text("Experimental measurements")):

        st.dataframe(
            {
                f"{task['x']['symbol']} ({task['x']['unit']})":
                    dataset.get_x(),
                f"{task['y']['symbol']} ({task['y']['unit']})":
                    dataset.get_y(),
            },
            use_container_width=True,
        )

    st.plotly_chart(
        create_experimental_plot(
            dataset,
            show_error_bars=False,
        ),
        use_container_width=True,
        key=f"{key}_original",
    )

    if stage >= len(STAGES):

        st.success(skill_text("Investigation completed!"))

        st.markdown(
            skill_text("You successfully identified experimental variables, "
            "selected a mathematical transformation, "
            "interpreted the gradient and intercept, "
            "determined gradient units and calculated "
            "a physical quantity.")
        )

        if st.button(
            skill_text("Restart investigation"),
            key=f"{key}_restart",
        ):

            for state_key in list(st.session_state):

                if state_key.startswith(f"{key}_"):
                    del st.session_state[state_key]

            st.rerun()

        return

    st.markdown(
        "### " + skill_text("Stage {number}: {title}", number=stage + 1, title=skill_text(STAGES[stage]))
    )

    def advance():
        st.session_state[stage_key] += 1
        st.rerun()

    start_stage(key, stage)

    if st.session_state.get("user_id"):

        from skills.mathematics.support_panel import (
            render_mathematics_support
        )

        render_mathematics_support(stage)

    from skills.mathematics.tutor_panel import (
        render_mathematics_tutor
    )

    render_mathematics_tutor(
        task, stage, key
    )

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

        if st.button(
            skill_text("Check variables"),
            key=f"{key}_check_variables",
            disabled=(
                independent is None
                or dependent is None
            ),
        ):

            correct = (
                independent == task["independent"]
                and dependent == task["dependent"]
            )

            if not track_answer(
                task, key, 0,
                {
                    "independent": independent,
                    "dependent": dependent
                },
                correct
            ):
                return

            if correct:
                advance()

            else:
                st.warning(
                    skill_text("Identify the quantity deliberately "
                    "changed or selected and the "
                    "measured response.")
                )

        render_tracked_hint(
            key, 0,
            "What does the researcher change? "
            "What quantity is measured in response?"
        )

    elif stage == 1:

        controlled = st.multiselect(
            skill_text("Select all controlled variables"),
            task["variable_options"], format_func=skill_text,
            key=f"{key}_controlled",
        )

        if st.button(
            skill_text("Check controlled variables"),
            key=f"{key}_check_controlled",
        ):

            correct = set(controlled) == set(task["controlled"])

            if not track_answer(
                task, key, 1, controlled, correct
            ):
                return

            if correct:
                advance()

            else:
                st.warning(
                    skill_text("Consider which conditions must "
                    "remain constant to isolate the "
                    "relationship under investigation.")
                )

        render_tracked_hint(
            key, 1,
            "Which quantities could influence the "
            "dependent variable apart from the "
            "independent variable?"
        )

    elif stage == 2:

        render_transformation_stage(
            task, dataset, key, advance
        )

    elif stage == 3:

        render_interpretation_stage(
            task, key, advance
        )

    elif stage == 4:

        render_calculation_stage(
            task, dataset, key, advance
        )

    elif stage == 5:

        from skills.mathematics.gradient_units_renderer import (
            render_gradient_units_stage
        )

        render_gradient_units_stage(
            task, key, advance, track_answer
        )

    elif stage == 6:

        from skills.mathematics.intercept_renderer import (
            render_intercept_stage
        )

        render_intercept_stage(
            task,
            dataset,
            key,
            advance,
            track_answer,
            TRANSFORMS
        )


def render_transformation_stage(
    task, dataset, key, advance
):

    st.markdown(
        skill_text("Choose transformations that produce "
        "a linear representation of the physical model.")
    )

    left, right = st.columns(2)

    with left:

        x_choice = st.selectbox(
            skill_text("Horizontal axis"),
            list(TRANSFORMS), format_func=skill_text,
            key=f"{key}_transform_x",
        )

    with right:

        y_choice = st.selectbox(
            skill_text("Vertical axis"),
            list(TRANSFORMS), format_func=skill_text,
            key=f"{key}_transform_y",
        )

    try:

        transformed = transform_dataset(
            dataset,
            TRANSFORMS[x_choice],
            TRANSFORMS[y_choice],
        )

        st.plotly_chart(
            create_experimental_plot(
                transformed,
                show_error_bars=False,
            ),
            use_container_width=True,
            key=f"{key}_transformed",
        )

    except ValueError as error:

        st.warning(str(error))
        return

    render_tracked_hint(
        key, 2,
        task["hint"],
        formula=task["model"]
    )

    if st.button(
        skill_text("Check transformation"),
        key=f"{key}_check_transformation",
    ):

        selected = [x_choice, y_choice]

        correct = selected in task["accepted_pairs"]

        if not track_answer(
            task, key, 2, selected, correct
        ):
            return

        if correct:

            st.session_state[
                f"{key}_accepted_pair"
            ] = selected

            advance()

        else:

            st.warning(
                skill_text("Rearrange the physical equation "
                "into the form Y = mX + c.")
            )


ALTERNATIVE_INTERPRETATIONS = {
    "LIN-P01": "Square root of half the acceleration",
    "LIN-P02": "2π divided by the square root of g",
    "LIN-P03": "Reciprocal of nRT",
}


def render_interpretation_stage(
    task, key, advance
):

    pair = st.session_state[
        f"{key}_accepted_pair"
    ]

    st.write(
        skill_text("Horizontal transformation: {value}", value=skill_text(pair[0]))
    )

    st.write(
        skill_text("Vertical transformation: {value}", value=skill_text(pair[1]))
    )

    options = list(task["interpretations"])

    correct = task["correct_interpretation"]

    if pair != task["preferred_pair"]:

        alternative = ALTERNATIVE_INTERPRETATIONS[
            task["id"]
        ]

        options[correct] = alternative

    answer = st.radio(
        skill_text("What does the gradient represent?"),
        options, format_func=skill_text,
        index=None,
        key=f"{key}_interpretation",
    )

    if st.button(
        skill_text("Check interpretation"),
        key=f"{key}_check_interpretation",
        disabled=answer is None,
    ):

        is_correct = answer == options[correct]

        if not track_answer(
            task, key, 3, answer, is_correct
        ):
            return

        if is_correct:
            advance()

        else:
            st.warning(
                skill_text("Compare the transformed physical "
                "equation with Y = mX + c.")
            )

    render_tracked_hint(
        key, 3,
        "Compare the physical model with Y = mX + c.",
        formula=task["model"]
    )



import math


def physical_quantity(task, pair, gradient):

    if task["id"] == "LIN-P01":

        value = (
            2 * gradient
            if pair == task["preferred_pair"]
            else 2 * gradient ** 2
        )

        return "Acceleration", value, "m/s²"

    if task["id"] == "LIN-P02":

        value = (
            4 * math.pi ** 2 / gradient
            if pair == task["preferred_pair"]
            else (2 * math.pi / gradient) ** 2
        )

        return "Gravitational acceleration", value, "m/s²"

    if task["id"] == "LIN-P03":

        value = (
            gradient
            if pair == task["preferred_pair"]
            else 1 / gradient
        )

        return "nRT", value, "J"

    if task["id"] == "LIN-P04":

        return "Time constant", -1 / gradient, "s"

    raise ValueError("Unknown practice task")


def render_calculation_stage(
    task, dataset, key, advance
):

    pair = st.session_state[
        f"{key}_accepted_pair"
    ]

    transformed = transform_dataset(
        dataset,
        TRANSFORMS[pair[0]],
        TRANSFORMS[pair[1]],
    )

    fit = linear_regression(transformed)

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
        key=f"{key}_final_graph",
    )

    st.metric(
        skill_text("Experimental gradient"),
        f"{fit.slope:.6g}",
    )

    name, expected, unit = physical_quantity(
        task,
        pair,
        fit.slope,
    )

    st.markdown(
        skill_text("Calculate **{quantity}** using the gradient.", quantity=skill_text(name))
    )

    answer = st.number_input(
        skill_text("Your answer ({unit})", unit=unit),
        value=None,
        format="%.6f",
        key=f"{key}_calculation",
    )

    if st.button(
        skill_text("Check calculation"),
        key=f"{key}_check_calculation",
        disabled=answer is None,
    ):

        correct = math.isclose(
            answer,
            expected,
            rel_tol=0.03,
            abs_tol=1e-8,
        )

        if not track_answer(
            task, key, 4, answer, correct
        ):
            return

        if correct:

            advance()

        else:

            st.warning(
                skill_text("Check the relationship between "
                "the gradient and the physical quantity.")
            )

    render_tracked_hint(
        key, 4,
        "Rearrange the expression for the gradient "
        "to isolate the required quantity.",
        formula=task["model"]
    )
