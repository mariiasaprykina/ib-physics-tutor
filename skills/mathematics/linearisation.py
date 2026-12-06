from skills.translations import skill_text

import streamlit as st

from skills.data_analysis.examples import (
    get_example,
    get_example_names,
)

from skills.data_analysis.transformations import (
    Transformation,
    transform_dataset,
)

from skills.data_analysis.plotting import (
    create_experimental_plot,
)

from skills.data_analysis.regression import (
    linear_regression,
)


TRANSFORMS = {
    "Original": Transformation.IDENTITY,
    "Square": Transformation.SQUARE,
    "Cube": Transformation.CUBE,
    "Square root": Transformation.SQRT,
    "Reciprocal": Transformation.RECIPROCAL,
    "Inverse square": Transformation.INVERSE_SQUARE,
    "Natural logarithm": Transformation.LN,
    "Common logarithm": Transformation.LOG10,
}


def render_linearisation_explore():

    st.subheader(skill_text("Explore graph linearisation"))

    st.markdown(
        skill_text("Investigate how mathematical transformations "
        "can turn a non-linear relationship into "
        "a straight line.")
    )

    name = st.selectbox(
        skill_text("Physical relationship"),
        get_example_names(), format_func=skill_text,
        key="t327_explore_dataset",
    )

    dataset = get_example(name)

    st.caption(
        skill_text("Illustrative experimental dataset "
        "created for skills training.")
    )

    st.dataframe(
        dataset.to_records(),
        use_container_width=True,
    )

    left, right = st.columns(2)

    with left:
        x_choice = st.selectbox(
            skill_text("Transform horizontal axis"),
            list(TRANSFORMS), format_func=skill_text,
            key="t327_explore_x",
        )

    with right:
        y_choice = st.selectbox(
            skill_text("Transform vertical axis"),
            list(TRANSFORMS), format_func=skill_text,
            key="t327_explore_y",
        )

    try:
        transformed = transform_dataset(
            dataset,
            TRANSFORMS[x_choice],
            TRANSFORMS[y_choice],
        )

        fit = linear_regression(transformed)

    except ValueError as exc:
        st.warning(str(exc))
        return

    left, right = st.columns(2)

    with left:
        st.markdown(skill_text("**Original relationship**"))

        original_figure = create_experimental_plot(
            dataset
        )

        st.plotly_chart(
            original_figure,
            use_container_width=True,
            key="t327_original_graph",
        )

    with right:
        st.markdown(skill_text("**Transformed relationship**"))

        transformed_figure = create_experimental_plot(
            transformed
        )

        st.plotly_chart(
            transformed_figure,
            use_container_width=True,
            key="t327_transformed_graph",
        )

    st.markdown(skill_text("### Investigate"))

    st.markdown(skill_text("""
- Which transformation produces a straight line?
- What physical relationship does it represent?
- What are the units of the transformed axes?
- What would the gradient represent?
    """))

    with st.expander(skill_text("Advanced mathematical analysis")):

        if fit.r_squared is not None:
            st.metric(
                skill_text("Coefficient of determination"),
                f"{fit.r_squared:.4f}",
            )

        st.caption(
            skill_text("R-squared is an optional exploratory "
            "statistic, not a required IB calculation.")
        )
