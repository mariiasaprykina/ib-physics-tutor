from skills.translations import skill_text
import streamlit as st

from .plotting import PlotLine

from .manual_fit import (
    evaluate_manual_line,
    evaluate_extreme_line
)

from .dataset_signature import dataset_signature


LINE_CONFIG = [
    (
        "best",
        "Best-fit line",
        "#171717",
        "#E4F6B6"
    ),
    (
        "maximum",
        "Maximum gradient",
        "#D97706",
        "#FFE4C7"
    ),
    (
        "minimum",
        "Minimum gradient",
        "#8055C5",
        "#E6DCFA"
    )
]


def render_manual_workspace(dataset):

    st.subheader(skill_text("Construct your gradient lines"))

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = (
        f"manual_workspace_{user_id}_"
        f"{dataset_signature(dataset)}"
    )

    x = dataset.get_x()
    y = dataset.get_y()

    x_span = max(x) - min(x)
    y_span = max(y) - min(y)

    gradient_step = max(
        y_span / max(x_span, 1e-12) / 100,
        1e-12
    )

    intercept_step = max(
        y_span / 100,
        1e-12
    )

    lines = []
    values = {}

    for line_id, title, color, background in LINE_CONFIG:

        st.markdown(
            f'<div style="background:{background};'
            'padding:16px;border-radius:16px;'
            'color:#171717;font-weight:bold;">'
            f'{skill_text(title)}</div>',
            unsafe_allow_html=True
        )

        c1, c2 = st.columns(2)

        slope = c1.number_input(
            skill_text("Gradient"),
            value=0.0,
            step=gradient_step,
            format="%.8g",
            key=f"{key}_{line_id}_slope"
        )

        intercept = c2.number_input(
            skill_text("Intercept"),
            value=float(sum(y) / len(y)),
            step=intercept_step,
            format="%.8g",
            key=f"{key}_{line_id}_intercept"
        )

        visible = st.checkbox(
            skill_text(f"Display {title.lower()}"),
            value=True,
            key=f"{key}_{line_id}_visible"
        )

        values[line_id] = {
            "gradient": slope,
            "intercept": intercept,
            "visible": visible
        }

        if visible:

            lines.append(
                PlotLine(
                    slope,
                    intercept,
                    title,
                    color,
                    "solid"
                    if line_id == "best"
                    else "dash"
                )
            )

    return lines, values


def render_manual_feedback(dataset, values):

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = (
        f"manual_feedback_{user_id}_"
        f"{dataset_signature(dataset)}"
    )

    if not st.button(
        skill_text("Check my gradient lines"),
        key=key
    ):
        return

    for line_id, title, color, background in LINE_CONFIG:

        st.markdown(f"**{skill_text(title)}**")

        value = values[line_id]

        slope = value["gradient"]
        intercept = value["intercept"]

        try:

            if line_id == "best":

                result = evaluate_manual_line(
                    dataset,
                    slope,
                    intercept
                )

                st.write(
                    skill_text("Uncertainty rectangles intersected:"),
                    f"{result.intersected_points}/"
                    f"{result.total_points}"
                )

                if result.acceptable:

                    st.success(
                        skill_text("The line is consistent with "
                        "measurement uncertainties.")
                    )

                    st.info(
                        skill_text("Check whether the experimental "
                        "points are balanced around the line.")
                    )

                else:

                    st.warning(
                        skill_text("Review the position of your line "
                        "relative to the uncertainty rectangles.")
                    )

            else:

                result = evaluate_extreme_line(
                    dataset,
                    slope,
                    intercept,
                    line_id
                )

                if result.close_to_extreme:

                    st.success(
                        skill_text("An acceptable extreme gradient.")
                    )

                elif result.acceptable:

                    st.info(
                        skill_text("Your line is acceptable. "
                        "Can you make its gradient more extreme?")
                    )

                else:

                    st.warning(
                        skill_text("The line misses one or more "
                        "uncertainty rectangles.")
                    )

        except ValueError as exc:

            st.warning(str(exc))


def render_manual_uncertainty(dataset, values):

    st.subheader(skill_text("Calculate gradient uncertainty"))

    best = values["best"]["gradient"]
    maximum = values["maximum"]["gradient"]
    minimum = values["minimum"]["gradient"]

    c1, c2, c3 = st.columns(3)

    c1.metric(skill_text("Best-fit gradient"), f"{best:.5g}")
    c2.metric(skill_text("Maximum gradient"), f"{maximum:.5g}")
    c3.metric(skill_text("Minimum gradient"), f"{minimum:.5g}")

    if not minimum <= best <= maximum:

        st.warning(
            skill_text("Check the order of your gradients.")
        )

        return

    st.latex(
        r"\Delta k="
        r"\frac{k_{\max}-k_{\min}}{2}"
    )

    expected = (maximum - minimum) / 2

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = (
        f"manual_uncertainty_{user_id}_"
        f"{dataset_signature(dataset)}"
    )

    answer = st.number_input(
        skill_text("Your calculated gradient uncertainty"),
        min_value=0.0,
        value=None,
        format="%.8g",
        key=f"{key}_answer"
    )

    if st.button(
        skill_text("Check calculation"),
        key=f"{key}_check"
    ):

        if answer is None:

            st.warning(skill_text("Enter your calculation."))

        elif abs(answer - expected) <= max(
            abs(expected) * 0.02,
            1e-8
        ):

            st.success(
                skill_text("Your calculation is correct "
                "for the gradients you selected.")
            )

        else:

            st.warning(
                skill_text("Check the difference between "
                "the maximum and minimum gradients.")
            )


def render_manual_uncertainty(dataset, values):

    st.subheader(skill_text("Calculate gradient uncertainty"))

    best = values["best"]["gradient"]
    maximum = values["maximum"]["gradient"]
    minimum = values["minimum"]["gradient"]

    c1, c2, c3 = st.columns(3)

    c1.metric(skill_text("Best-fit gradient"), f"{best:.5g}")
    c2.metric(skill_text("Maximum gradient"), f"{maximum:.5g}")
    c3.metric(skill_text("Minimum gradient"), f"{minimum:.5g}")

    if not minimum <= best <= maximum:

        st.warning(
            skill_text("Check the order of your gradients.")
        )

        return

    st.latex(
        r"\Delta k="
        r"\frac{k_{\max}-k_{\min}}{2}"
    )

    expected = (maximum - minimum) / 2

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = (
        f"manual_uncertainty_{user_id}_"
        f"{dataset_signature(dataset)}"
    )

    answer = st.number_input(
        skill_text("Your calculated gradient uncertainty"),
        min_value=0.0,
        value=None,
        format="%.8g",
        key=f"{key}_answer"
    )

    if st.button(
        skill_text("Check calculation"),
        key=f"{key}_check"
    ):

        if answer is None:

            st.warning(skill_text("Enter your calculation."))

        elif abs(answer - expected) <= max(
            abs(expected) * 0.02,
            1e-8
        ):

            st.success(
                skill_text("Your calculation is correct "
                "for the gradients you selected.")
            )

        else:

            st.warning(
                skill_text("Check the difference between "
                "the maximum and minimum gradients.")
            )
