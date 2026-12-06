from skills.data_analysis.graph_localization import localize_figure
from skills.translations import skill_text
import streamlit as st

from skills.data_analysis.examples import get_example
from skills.data_analysis.transformations import (
    Transformation,
    transform_dataset,
)
from skills.data_analysis.plotting import (
    create_experimental_plot,
)


TRANSFORMATIONS = {
    "Original": Transformation.IDENTITY,
    "Square": Transformation.SQUARE,
    "Square root": Transformation.SQRT,
    "Reciprocal": Transformation.RECIPROCAL,
    "Inverse square": Transformation.INVERSE_SQUARE,
    "Natural logarithm": Transformation.LN,
}


def render_linearisation_demo(block, skill_id):

    key = f"{skill_id}_{block['id']}"

    dataset = get_example(block["dataset"])

    with st.container(border=True):

        st.markdown("#### " + skill_text(block["content"]))

        st.caption(
            skill_text("Illustrative data for learning purposes.")
        )

        if block.get("model"):
            st.latex(block["model"])

        left, right = st.columns(2)

        with left:
            x_choice = st.selectbox(
                skill_text("Horizontal axis transformation"),
                list(TRANSFORMATIONS),
                format_func=skill_text, key=f"{key}_x",
            )

        with right:
            y_choice = st.selectbox(
                skill_text("Vertical axis transformation"),
                list(TRANSFORMATIONS),
                format_func=skill_text, key=f"{key}_y",
            )

        try:
            transformed = transform_dataset(
                dataset,
                TRANSFORMATIONS[x_choice],
                TRANSFORMATIONS[y_choice],
            )

        except ValueError as error:
            st.warning(str(error))
            return

        left, right = st.columns(2)

        with left:
            st.markdown(skill_text("**Original graph**"))

            st.plotly_chart(
                localize_figure(create_experimental_plot(dataset)),
                use_container_width=True,
                key=f"{key}_original",
            )

        with right:
            st.markdown(skill_text("**Transformed graph**"))

            st.plotly_chart(
                localize_figure(create_experimental_plot(transformed)),
                use_container_width=True,
                key=f"{key}_transformed",
            )

        with st.expander(skill_text("Compare numerical data")):

            st.markdown(skill_text("Original data"))
            st.dataframe(dataset.to_records())

            st.markdown(skill_text("Transformed data"))
            st.dataframe(transformed.to_records())

        if block.get("guiding_question"):
            st.markdown(skill_text(block["guiding_question"]))

        if st.button(
            skill_text("Check transformation"),
            key=f"{key}_check",
        ):

            selected = [x_choice, y_choice]

            if selected in block["accepted_pairs"]:

                st.success(
                    skill_text("This transformation is consistent "
                    "with the linearised physical model.")
                )

                st.markdown(skill_text(block["explanation"]))

            else:

                st.warning(
                    skill_text("Try rearranging the physical equation "
                    "into the form Y = mX + c.")
                )

        with st.expander(skill_text("Need a hint?")):
            st.markdown(skill_text(block["hint"]))
