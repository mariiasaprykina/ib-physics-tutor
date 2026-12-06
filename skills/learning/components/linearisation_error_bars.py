from skills.data_analysis.graph_localization import localize_figure
from skills.translations import skill_text
import math
import streamlit as st
import pandas as pd

from skills.data_analysis.dataset import (
    ExperimentalDataset,
    Variable,
)

from skills.data_analysis.transformations import (
    Transformation,
    transform_dataset,
)

from skills.data_analysis.plotting import (
    create_experimental_plot,
)


def render_linearisation_error_bars(block, skill_id):

    key = f"{skill_id}_{block['id']}"

    st.markdown(skill_text("#### How linearisation changes error bars"))

    st.write(
        skill_text("Investigate how a constant uncertainty in "
        "the measured period changes after squaring.")
    )

    uncertainty = st.slider(
        skill_text("Absolute period uncertainty (s)"),
        min_value=0.01,
        max_value=0.20,
        value=0.05,
        step=0.01,
        key=f"{key}_uncertainty"
    )

    dataset = ExperimentalDataset(
        title="Simple pendulum",
        x_variable=Variable(
            name="Pendulum length",
            symbol="L",
            unit="m"
        ),
        y_variable=Variable(
            name="Period",
            symbol="T",
            unit="s"
        ),
        measurements=[]
    )

    gravity = 9.81

    for length in [0.10, 0.20, 0.40, 0.60, 0.80]:

        period = 2 * math.pi * math.sqrt(
            length / gravity
        )

        dataset.add_measurement(
            length,
            period,
            dy=uncertainty
        )

    transformed = transform_dataset(
        dataset,
        Transformation.IDENTITY,
        Transformation.SQUARE
    )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown(skill_text("**Original graph**"))

        fig = create_experimental_plot(
            dataset,
            show_error_bars=True
        )

        fig.update_layout(height=350)

        st.plotly_chart(
            localize_figure(fig),
            use_container_width=True,
            key=f"{key}_original"
        )

    with c2:

        st.markdown(skill_text("**Linearised graph**"))

        fig = create_experimental_plot(
            transformed,
            show_error_bars=True
        )

        fig.update_layout(height=350)

        st.plotly_chart(
            localize_figure(fig),
            use_container_width=True,
            key=f"{key}_transformed"
        )

    st.latex(
        r"\Delta(T^2)\approx2T\Delta T"
    )

    table = pd.DataFrame({
        "L (m)": dataset.get_x(),
        "T (s)": dataset.get_y(),
        "ΔT (s)": dataset.get_dy(),
        "T² (s²)": transformed.get_y(),
        "Δ(T²) (s²)": transformed.get_dy()
    })

    st.dataframe(
        table.round(4),
        hide_index=True,
        use_container_width=True
    )

    with st.expander(skill_text("Guiding question")):

        st.write(
            skill_text("Why do the transformed error bars "
            "become larger as the period increases?")
        )

        if st.button(
            skill_text("Reveal explanation"),
            key=f"{key}_explanation"
        ):

            st.markdown(
                skill_text(r"Although $\Delta T$ is constant, "
                r"$\Delta(T^2)$ is proportional to $T$.")
            )

    st.caption(
        skill_text("Idealised pendulum data. "
        "First-order uncertainty propagation. "
        "Length uncertainty is neglected.")
    )
