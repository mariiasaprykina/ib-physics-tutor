from skills.translations import skill_text
import streamlit as st

from .analysis_storage import (
    save_graph_analysis,
    get_graph_analysis
)

from .dataset_signature import (
    dataset_signature,
    is_analysis_current
)

from .graph_export import serialize_graph

from .plotting import create_experimental_plot


def render_save_panel(
    investigation_id,
    dataset,
    data,
    figure,
    x_choice,
    y_choice,
    fit,
    bounds,
    lines,
    show_fit,
    manual_values=None
):

    st.divider()

    st.markdown(
        '<div style="background:#171717;'
        'padding:24px;border-radius:20px;">'
        '<div style="color:#C5F542;font-size:12px;">'
        'SCIENTIFIC INQUIRY / DATA ANALYSIS'
        '</div>'
        '<div style="color:white;font-size:26px;'
        'font-weight:bold;">'
        'Save your analysis'
        '</div></div>',
        unsafe_allow_html=True
    )

    previous = get_graph_analysis(
        investigation_id
    )

    if previous:

        if is_analysis_current(dataset, previous):

            st.success(
                skill_text("A saved analysis is available.")
            )

        else:

            st.warning(
                skill_text("Your experimental data have changed. "
                "Update your analysis before exporting.")
            )

    st.markdown(
        '<div style="background:#E6DCFA;'
        'padding:18px;border-radius:16px;'
        'color:#171717;margin-top:12px;">'
        '<b>Explain your linearization</b><br>'
        'Why did you choose these transformations?'
        '</div>',
        unsafe_allow_html=True
    )

    current = (
        previous
        if is_analysis_current(dataset, previous)
        else {}
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    key = (
        f"{user_id}_{investigation_id}_"
        f"{dataset_signature(dataset)}_"
        f"{x_choice}_{y_choice}"
    )

    if (
        current.get("x_transformation") != x_choice
        or current.get("y_transformation") != y_choice
    ):
        current = {}

    reasoning = st.text_area(
        "Justification of the transformation",
        value=current.get("reasoning", ""),
        key=f"{key}_reasoning"
    )

    st.markdown(
        '<div style="background:#DCECFB;'
        'padding:18px;border-radius:16px;'
        'color:#171717;">'
        '<b>Gradient and physical meaning</b><br>'
        'Explain your calculations and include units.'
        '</div>',
        unsafe_allow_html=True
    )

    calculations = st.text_area(
        "Your gradient calculations",
        value=current.get("calculations", ""),
        key=f"{key}_calculations"
    )

    interpretation = st.text_area(
        "Physical interpretation",
        value=current.get("interpretation", ""),
        key=f"{key}_interpretation"
    )

    uncertainty_reasoning = st.text_area(
        "Explanation of gradient uncertainty",
        value=current.get(
            "uncertainty_reasoning", ""
        ),
        key=f"{key}_uncertainty"
    )

    if st.button(
        "Save analysis to Research Report",
        type="primary",
        key=f"{key}_save"
    ):

        original_figure = create_experimental_plot(
            dataset,
            show_error_bars=True
        )

        analysis = {

            "dataset_signature": dataset_signature(
                dataset
            ),

            "x_transformation": x_choice,

            "y_transformation": y_choice,

            "x_axis": {
                "symbol": data.x_variable.symbol,
                "unit": data.x_variable.unit
            },

            "y_axis": {
                "symbol": data.y_variable.symbol,
                "unit": data.y_variable.unit
            },

            "original_data": dataset.to_records(),

            "transformed_data": data.to_records(),

            "original_graph": serialize_graph(
                original_figure
            ),

            "selected_graph": serialize_graph(
                figure
            ),

            "displayed_lines": [
                {
                    "label": line.label,
                    "gradient": line.slope,
                    "intercept": line.intercept
                }
                for line in lines
            ],

            "automatic_regression": (
                fit.to_dict()
                if show_fit
                else None
            ),

            "automatic_gradient_uncertainty": (
                {
                    "minimum_gradient":
                        bounds.minimum_gradient,

                    "maximum_gradient":
                        bounds.maximum_gradient,

                    "gradient_uncertainty":
                        bounds.gradient_uncertainty
                }
                if bounds is not None
                else None
            ),

            "analysis_method": (
                "manual"
                if manual_values is not None
                else "automatic"
            ),

            "manual_lines": manual_values,

            "reasoning": reasoning,

            "calculations": calculations,

            "interpretation": interpretation,

            "uncertainty_reasoning":
                uncertainty_reasoning
        }

        save_graph_analysis(
            investigation_id,
            analysis
        )

        st.success(
            skill_text("Your analysis has been saved "
            "to the Research Report.")
        )
