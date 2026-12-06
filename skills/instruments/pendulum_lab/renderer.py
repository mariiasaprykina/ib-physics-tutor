from skills.translations import skill_text

from skills.data_analysis.transfer import (
    transfer_dataset,
    get_transferred_dataset
)

from skills.data_analysis.renderer import (
    render_graph_analysis
)

import pandas as pd
import streamlit as st

from .physics import PendulumParameters

from .component import (
    render_pendulum_component
)

from .measurements import (
    PendulumMeasurement,
    create_length_period_dataset
)


def render_pendulum_lab(show_embedded_analysis=True):

    st.title(skill_text("Simple Pendulum Laboratory"))

    st.caption(
        skill_text("IB Physics | Experimental investigation")
    )

    st.subheader(skill_text("Experimental setup"))

    c1, c2 = st.columns(2)

    with c1:

        length = st.slider(
            skill_text("Pendulum length (m)"),
            0.20, 1.20, 0.60, 0.05
        , key="pendulum_length")

        angle = st.slider(
            skill_text("Initial angle (°)"),
            5, 90, 10
        , key="pendulum_angle")

    with c2:

        mass = st.slider(
            skill_text("Bob mass (kg)"),
            0.05, 0.50, 0.10, 0.05
        , key="pendulum_mass")

        gravity = st.slider(
            skill_text("Gravitational acceleration (m/s²)"),
            1.0, 20.0, 9.81, 0.01
        , key="pendulum_gravity")

    parameters = PendulumParameters(
        length=length,
        initial_angle=angle,
        mass=mass,
        gravity=gravity
    )

    with st.expander(skill_text("Measurement uncertainties")):

        dx = st.number_input(
            skill_text("Length uncertainty (m)"),
            min_value=0.0,
            value=0.001,
            step=0.001,
            format="%.4f"
        , key="pendulum_dx")

        dt = st.number_input(
            skill_text("Total timing uncertainty (s)"),
            min_value=0.0,
            value=0.20,
            step=0.01
        , key="pendulum_dt")

        st.caption(
            skill_text("Consider stopwatch resolution "
            "and human reaction time.")
        )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    records_key = f"pendulum_records_{user_id}"
    events_key = f"pendulum_events_{user_id}"

    if records_key not in st.session_state:
        st.session_state[records_key] = []

    if events_key not in st.session_state:
        st.session_state[events_key] = set()

    records = st.session_state[records_key]
    processed = st.session_state[events_key]

    event = render_pendulum_component(
        parameters,
        key=f"pendulum_lab_{user_id}"
    )

    with st.expander("Debug: measurement event"):
        st.write("Received event:", event)

    if event and event.get("event_id") not in processed:

        try:

            measurement = PendulumMeasurement(
                length=float(event["length"]),
                length_uncertainty=dx,
                initial_angle=float(
                    event["initial_angle"]
                ),
                mass=float(event["mass"]),
                gravity=float(event["gravity"]),
                oscillations=int(
                    event["oscillations"]
                ),
                measured_time=float(
                    event["measured_time"]
                ),
                time_uncertainty=dt
            )

            records.append(measurement)

            processed.add(event["event_id"])

            st.success(skill_text("Measurement recorded."))

            observed = event.get(
                "observed_oscillations"
            )

            if (
                event.get("assisted_counting")
                and observed is not None
                and observed != measurement.oscillations
            ):

                st.warning(
                    skill_text(
                        "Entered oscillations: {entered}. Observed complete oscillations: {observed}. Check your measurement.",
                        entered=measurement.oscillations,
                        observed=observed
                    )
                )


        except (ValueError, KeyError, TypeError) as exc:

            st.error(str(exc))

    st.subheader(skill_text("Experimental notebook"))

    if not records:

        st.info(
            skill_text("Release the pendulum and measure "
            "the time for several oscillations.")
        )

        return

    frame = pd.DataFrame([
        {
            "L (m)": m.length,
            "Angle (°)": m.initial_angle,
            "Mass (kg)": m.mass,
            "g (m/s²)": m.gravity,
            "Oscillations": m.oscillations,
            "Time (s)": m.measured_time,
            "Period (s)": m.period,
            "ΔT (s)": m.period_uncertainty
        }
        for m in records
    ])

    st.dataframe(
        frame,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        skill_text("Download raw measurements"),
        frame.to_csv(index=False),
        file_name="pendulum_measurements.csv",
        mime="text/csv"
    , key="pendulum_download_raw")

    st.subheader(skill_text("Data processing"))

    try:

        dataset = create_length_period_dataset(
            records
        )

        processed_frame = pd.DataFrame(
            dataset.to_records()
        )

        st.dataframe(
            processed_frame,
            use_container_width=True
        )

        st.download_button(
            skill_text("Export to Graph Analysis Tool"),
            processed_frame.to_csv(index=False),
            file_name="pendulum_graph_data.csv",
            mime="text/csv"
        , key="pendulum_export_graph")



        st.write("DEBUG: Data points", len(dataset))
        st.write("DEBUG: Lengths", dataset.get_x())

        enough_data = len(dataset) >= 2

        st.caption(
            skill_text("Available data points: {count}", count=len(dataset))
        )

        if not enough_data:
            st.info(
                skill_text("Record measurements for at least "
                "two different pendulum lengths.")
            )

        if st.button(
            skill_text("Analyse experimental data"),
            type="primary",
            key="pendulum_analyse",
            disabled=not enough_data
        ):

            transfer_dataset(
                dataset,
                source="Simple Pendulum Laboratory",
                metadata={
                    "investigation": "length_period",
                    "initial_angle": records[0].initial_angle,
                    "gravity": records[0].gravity,
                    "mass": records[0].mass
                }
            )

            st.session_state["graph_mode"] = "Experiment"

            st.session_state[
                f"pendulum_show_analysis_{user_id}"
            ] = True

    except ValueError as exc:

        st.warning(str(exc))

    if st.button(skill_text("Delete last measurement"), key="pendulum_delete_last"):

        records.pop()
        st.rerun()

    if st.button(skill_text("Clear all measurements"), key="pendulum_clear_all"):

        records.clear()
        st.rerun()


    if st.session_state.get(
        f"pendulum_show_analysis_{user_id}",
        False
    ):

        transferred = get_transferred_dataset()

        if transferred is not None:

            st.divider()

            if st.button(
                skill_text("Close graph analysis"),
                key="close_pendulum_analysis"
            ):

                st.session_state[
                    f"pendulum_show_analysis_{user_id}"
                ] = False

                st.rerun()

            render_graph_analysis(
                experimental_dataset=transferred["dataset"]
            )
