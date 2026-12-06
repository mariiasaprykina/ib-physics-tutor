from skills.data_analysis.graph_localization import localize_figure
from skills.translations import skill_text
from .manual_workspace import (
    render_manual_workspace,
    render_manual_feedback,
    render_manual_uncertainty
)

from .save_panel import render_save_panel
from .transfer import get_transferred_dataset
import math
import pandas as pd
import streamlit as st

from .examples import (
    get_example,
    get_example_names
)

from .data_input import render_data_input

from .transformations import (
    Transformation,
    transform_dataset
)

from .regression import linear_regression

from .uncertainty import (
    calculate_gradient_uncertainty
)

from .manual_fit import (
    evaluate_manual_line,
    evaluate_extreme_line
)

from .plotting import (
    PlotLine,
    create_experimental_plot,
    create_residual_plot
)


TRANSFORMATIONS = {
    "Original": Transformation.IDENTITY,
    "Square": Transformation.SQUARE,
    "Cube": Transformation.CUBE,
    "Square root": Transformation.SQRT,
    "Reciprocal": Transformation.RECIPROCAL,
    "Inverse square": Transformation.INVERSE_SQUARE,
    "Natural logarithm": Transformation.LN,
    "Common logarithm": Transformation.LOG10
}


def render_manual_controls(
    dataset,
    line_type,
    key
):

    x = dataset.get_x()
    y = dataset.get_y()

    x_span = max(x) - min(x)
    y_span = max(y) - min(y)

    scale = max(
        y_span / max(x_span, 1e-12),
        1e-12
    )

    c1, c2 = st.columns(2)

    slope = c1.number_input(
        "Gradient",
        value=0.0,
        step=scale / 100,
        format="%.8g",
        key=f"{key}_slope"
    )

    intercept = c2.number_input(
        "Intercept",
        value=float(sum(y) / len(y)),
        step=max(y_span / 100, 1e-12),
        format="%.8g",
        key=f"{key}_intercept"
    )

    line = PlotLine(
        slope,
        intercept,
        "Your line",
        "#9333ea"
    )

    if st.button(
        skill_text("Check my line"),
        key=f"{key}_check"
    ):

        try:

            if line_type == "Best-fit line":

                result = evaluate_manual_line(
                    dataset,
                    slope,
                    intercept
                )

                st.write(
                    f"Uncertainty rectangles intersected: "
                    f"{result.intersected_points}/"
                    f"{result.total_points}"
                )

                if result.acceptable:

                    st.success(
                        skill_text("Your line is consistent with "
                        "the measurement uncertainties.")
                    )

                    st.info(
                        skill_text("Now check whether the points "
                        "are balanced around your line.")
                    )

                else:

                    st.warning(
                        skill_text("Review the position of your "
                        "line relative to the error bars.")
                    )

            else:

                result = evaluate_extreme_line(
                    dataset,
                    slope,
                    intercept,
                    "maximum"
                    if line_type == "Maximum gradient"
                    else "minimum"
                )

                if result.close_to_extreme:

                    st.success(
                        skill_text("You found an acceptable "
                        "extreme gradient.")
                    )

                elif result.acceptable:

                    st.info(
                        skill_text("Your line is acceptable, but "
                        "try changing its gradient further.")
                    )

                else:

                    st.warning(
                        skill_text("Your line misses at least "
                        "one uncertainty rectangle.")
                    )

        except ValueError as exc:

            st.warning(str(exc))

    return line


def render_graph_analysis(
    experimental_dataset=None,
    investigation_id=None
):

    st.title(skill_text("Graph Analysis Tool"))

    st.caption(
        skill_text("IB Physics | Linearization, gradients "
        "and experimental uncertainties")
    )

    mode = st.radio(
        skill_text("Learning mode"),
        ["Explore", "Learn", "Practice", "Research", "Experiment", "Assessment"],
        horizontal=True,
        format_func=skill_text, key="graph_mode"
    )

    if mode == "Assessment":

        from .assessment_renderer import render_graph_assessment

        render_graph_assessment()
        return

    if mode == "Experiment":

        transferred = get_transferred_dataset()

        if experimental_dataset is not None:

            dataset = experimental_dataset

        elif transferred is not None:

            dataset = transferred["dataset"]

            st.caption(
                "Data source: "
                + transferred["source"]
            )

        else:

            st.info(
                skill_text("Complete a virtual experiment first.")
            )

            return

        st.success(
            f"Experimental data loaded: "
            f"{len(dataset)} data points."
        )

    elif mode == "Research":

        dataset = render_data_input(
            key="research_graph"
        )

        if dataset is None:
            return

    else:

        example = st.selectbox(
            skill_text("Select experiment"),
            get_example_names(),
            format_func=skill_text, key="graph_example"
        )

        dataset = get_example(example)

        st.caption(
            skill_text("Synthetic educational dataset")
        )

    if mode == "Learn":

        with st.expander(
            skill_text("Learning objectives"),
            expanded=True
        ):

            st.markdown(skill_text("""
- Identify the independent and dependent variables.
- Select an appropriate transformation.
- Obtain a linear relationship.
- Construct a suitable straight line.
- Determine the gradient and its physical meaning.
- Estimate gradient uncertainty.
            """))

    st.subheader(skill_text("Axis transformations"))

    c1, c2 = st.columns(2)

    x_choice = c1.selectbox(
        "X-axis",
        list(TRANSFORMATIONS),
        key="graph_x_transform"
    )

    y_choice = c2.selectbox(
        "Y-axis",
        list(TRANSFORMATIONS),
        key="graph_y_transform"
    )

    try:

        data = transform_dataset(
            dataset,
            x_transform=TRANSFORMATIONS[x_choice],
            y_transform=TRANSFORMATIONS[y_choice]
        )

        fit = linear_regression(data)

    except ValueError as exc:

        st.error(str(exc))
        return

    if mode == "Learn":

        st.info(
            skill_text("Which transformation produces "
            "an approximately linear relationship? "
            "Explain your choice using a physical model.")
        )

    c1, c2, c3 = st.columns(3)

    show_errors = c1.checkbox(
        "Error bars",
        value=True,
        key="graph_errors"
    )

    show_rectangles = c2.checkbox(
        "Uncertainty rectangles",
        key="graph_rectangles"
    )

    show_origin = c3.checkbox(
        "Include origin",
        key="graph_origin"
    )

    lines = []
    bounds = None
    show_fit = False
    show_residuals = False

    analysis_method = "Automatic analysis"
    manual_values = None

    if mode in ("Research", "Experiment"):

        analysis_method = st.radio(
            skill_text("Analysis method"),
            [
                "Automatic analysis",
                "Manual analysis"
            ],
            horizontal=True,
            format_func=skill_text, key="graph_analysis_method"
        )

    if analysis_method == "Manual analysis":

        lines, manual_values = render_manual_workspace(
            data
        )

    elif mode in ("Explore", "Research", "Experiment"):

        c1, c2, c3 = st.columns(3)

        show_fit = c1.checkbox(
            "Automatic best-fit line",
            key="graph_auto_fit"
        )

        show_extremes = c2.checkbox(
            "Extreme gradient lines",
            key="graph_extremes"
        )

        show_residuals = c3.checkbox(
            "Residual plot",
            key="graph_residuals"
        )

        if show_fit:

            lines.append(
                PlotLine(
                    fit.slope,
                    fit.intercept,
                    "Best-fit line",
                    "#2563eb"
                )
            )

        if show_extremes:

            try:

                bounds = calculate_gradient_uncertainty(
                    data
                )

                lines.extend([
                    PlotLine(
                        bounds.maximum_line.slope,
                        bounds.maximum_line.intercept,
                        "Maximum gradient",
                        "#dc2626",
                        "dash"
                    ),
                    PlotLine(
                        bounds.minimum_line.slope,
                        bounds.minimum_line.intercept,
                        "Minimum gradient",
                        "#16a34a",
                        "dash"
                    )
                ])

            except ValueError as exc:

                st.warning(str(exc))

    else:

        st.subheader(skill_text("Construct your line"))

        line_type = st.selectbox(
            skill_text("Line type"),
            [
                "Best-fit line",
                "Maximum gradient",
                "Minimum gradient"
            ],
            format_func=skill_text, key="graph_line_type"
        )

        manual_key = (
            f"manual_{mode}_{dataset.title}_"
            f"{x_choice}_{y_choice}_{line_type}"
        )

        line = render_manual_controls(
            data,
            line_type,
            manual_key
        )

        lines.append(line)


    fig = create_experimental_plot(
        data,
        lines=lines,
        show_error_bars=show_errors,
        show_uncertainty_rectangles=show_rectangles,
        show_origin=show_origin
    )

    st.plotly_chart(
        localize_figure(fig),
        use_container_width=True
    )

    if manual_values is not None:

        render_manual_feedback(
            data,
            manual_values
        )

        render_manual_uncertainty(
            data,
            manual_values
        )

    if show_fit:

        c1, c2 = st.columns(2)

        c1.metric(
            "Gradient",
            f"{fit.slope:.5g}"
        )

        c2.metric(
            "Intercept",
            f"{fit.intercept:.5g}"
        )

        with st.expander(skill_text("Advanced statistics")):

            st.write(
                skill_text("R²:"),
                fit.r_squared
            )

            st.write(
                skill_text("Regression slope standard error:"),
                fit.slope_uncertainty
            )

    if bounds is not None:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Minimum gradient",
            f"{bounds.minimum_gradient:.5g}"
        )

        c2.metric(
            "Maximum gradient",
            f"{bounds.maximum_gradient:.5g}"
        )

        c3.metric(
            "Gradient uncertainty",
            f"{bounds.gradient_uncertainty:.5g}"
        )

        st.latex(
            r"\Delta k="
            r"\frac{k_{\max}-k_{\min}}{2}"
        )

    with st.expander(skill_text("Original measurements")):

        st.dataframe(
            dataset.to_records(),
            use_container_width=True
        )

    with st.expander(
        skill_text("Transformed measurements"),
        expanded=True
    ):

        frame = pd.DataFrame(
            data.to_records()
        )

        st.dataframe(
            frame,
            use_container_width=True
        )

        st.download_button(
            "Download transformed data",
            data=frame.to_csv(index=False),
            file_name="transformed_data.csv",
            mime="text/csv",
            key="graph_download"
        )

    if show_residuals:

        st.plotly_chart(
            localize_figure(create_residual_plot(data, fit)),
            use_container_width=True
        )


    if (
        mode == "Experiment"
        and investigation_id is not None
        and experimental_dataset is not None
    ):

        render_save_panel(
            investigation_id=investigation_id,
            dataset=dataset,
            data=data,
            figure=fig,
            x_choice=x_choice,
            y_choice=y_choice,
            fit=fit,
            bounds=bounds,
            lines=lines,
            show_fit=show_fit,
            manual_values=manual_values
        )
