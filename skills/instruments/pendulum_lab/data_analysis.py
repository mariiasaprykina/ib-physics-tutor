from .localization import localized_dataframe
from skills.translations import skill_text

import pandas as pd
import streamlit as st

from .measurements import create_length_period_dataset

from skills.data_analysis.renderer import (
    render_graph_analysis
)


def render_pendulum_data_analysis():

    st.header(skill_text("Experimental Data Analysis"))

    st.caption(
        skill_text("Process and interpret your own "
        "experimental measurements.")
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    records_key = f"pendulum_records_{user_id}"

    records = st.session_state.get(
        records_key, []
    )

    if not records:

        st.info(
            skill_text("Collect measurements in the "
            "Experiment tab first.")
        )

        return

    lengths = sorted({
        measurement.length
        for measurement in records
    })

    c1, c2, c3 = st.columns(3)

    c1.metric(
        skill_text("Measurements"),
        len(records)
    )

    c2.metric(
        skill_text("Different lengths"),
        len(lengths)
    )

    c3.metric(
        skill_text("Target lengths"),
        "5"
    )

    st.progress(
        min(len(lengths) / 5, 1.0)
    )

    if len(lengths) < 5:

        st.warning(
            skill_text("For a more informative investigation, "
            "collect measurements for at least "
            "five different lengths.")
        )

    st.subheader(skill_text("1. Raw measurements"))

    raw_frame = pd.DataFrame([
        {
            "Length (m)": m.length,
            "Angle (°)": m.initial_angle,
            "Mass (kg)": m.mass,
            "Gravity (m/s²)": m.gravity,
            "Oscillations": m.oscillations,
            "Time (s)": m.measured_time,
            "Period (s)": m.period,
            "Period uncertainty (s)": (
                m.period_uncertainty
            )
        }
        for m in records
    ])

    st.dataframe(
        localized_dataframe(raw_frame),
        use_container_width=True,
        hide_index=True
    )

    st.subheader(skill_text("2. Repeated measurements"))

    repetitions = (
        raw_frame.groupby("Length (m)")
        .size()
        .reset_index(name="Repetitions")
    )

    st.dataframe(
        localized_dataframe(repetitions),
        hide_index=True,
        use_container_width=True
    )

    if (repetitions["Repetitions"] < 3).any():

        st.warning(
            skill_text("Aim for at least three repeated "
            "measurements at each length.")
        )

    with st.expander(skill_text("How is the period calculated?")):

        st.latex(r"T=\frac{t}{N}")

        st.latex(
            r"\overline{T}="
            r"\frac{1}{n}\sum_{i=1}^{n}T_i"
        )

        st.markdown(skill_text("""
- t: total measured time
- N: number of complete oscillations
- n: number of repeated measurements
- T: period of one oscillation
        """))

    st.subheader(skill_text("3. Processed data"))

    try:

        dataset = create_length_period_dataset(
            records
        )

    except ValueError as exc:

        st.warning(str(exc))

        st.info(
            skill_text("Check that the controlled variables "
            "remain constant throughout the investigation.")
        )

        return

    frame = pd.DataFrame(
        dataset.to_records()
    )

    frame = frame.rename(columns={
        "x": "L (m)",
        "y": "Mean T (s)",
        "dx": "ΔL (m)",
        "dy": "ΔT (s)"
    })

    st.dataframe(
        localized_dataframe(frame),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        skill_text("Download processed data"),
        frame.to_csv(index=False),
        file_name="pendulum_processed_data.csv",
        mime="text/csv",
        key="download_pendulum_processed"
    )

    if len(dataset) < 2:

        st.info(
            skill_text("At least two different lengths "
            "are required to construct a graph.")
        )

        return

    st.subheader(skill_text("4. Graph analysis"))

    st.markdown(skill_text("""
Investigate the relationship between the
pendulum length and its period.

Choose a suitable transformation and
explain why it produces a linear relationship.
    """))

    if st.session_state.get("graph_mode") != "Experiment":
        st.session_state["graph_mode"] = "Experiment"

    render_graph_analysis(
        experimental_dataset=dataset,
        investigation_id="PENDULUM-01"
    )
