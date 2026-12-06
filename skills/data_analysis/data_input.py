from skills.translations import skill_text
import pandas as pd
import streamlit as st

from .dataset import (
    Variable,
    ExperimentalDataset
)


def optional_number(value):

    if pd.isna(value):
        return None

    return float(value)


def render_data_input(key="graph_data"):

    st.subheader(skill_text("Experimental data"))

    title = st.text_input(
        skill_text("Experiment title"),
        skill_text("My investigation"),
        key=f"{key}_title"
    )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("**" + skill_text("Independent variable") + "**")

        x_name = st.text_input(
            skill_text("Variable name"),
            skill_text("Length"),
            key=f"{key}_xn"
        )

        x_symbol = st.text_input(
            skill_text("Symbol"),
            "L",
            key=f"{key}_xs"
        )

        x_unit = st.text_input(
            skill_text("Unit"),
            "m",
            key=f"{key}_xu"
        )

    with c2:

        st.markdown("**" + skill_text("Dependent variable") + "**")

        y_name = st.text_input(
            skill_text("Variable name"),
            skill_text("Period"),
            key=f"{key}_yn"
        )

        y_symbol = st.text_input(
            skill_text("Symbol"),
            "T",
            key=f"{key}_ys"
        )

        y_unit = st.text_input(
            skill_text("Unit"),
            "s",
            key=f"{key}_yu"
        )

    uploaded = st.file_uploader(
        skill_text("Upload CSV (columns: x, y, dx, dy)"),
        type=["csv"],
        key=f"{key}_csv"
    )

    if uploaded is not None:

        try:

            frame = pd.read_csv(uploaded)

            if not {"x", "y"}.issubset(frame.columns):
                raise ValueError(
                    skill_text("CSV must contain x and y columns.")
                )

            for column in ("dx", "dy"):

                if column not in frame.columns:
                    frame[column] = None

            frame = frame[["x", "y", "dx", "dy"]]

        except Exception as exc:

            st.error(str(exc))
            return None

    else:

        frame = pd.DataFrame({
            "x": [None] * 5,
            "y": [None] * 5,
            "dx": [None] * 5,
            "dy": [None] * 5
        }, dtype=float)

    edited = st.data_editor(
        frame,
        num_rows="dynamic",
        hide_index=True,
        use_container_width=True,
        column_config={
            "x": st.column_config.NumberColumn(
                x_symbol
            ),
            "y": st.column_config.NumberColumn(
                y_symbol
            ),
            "dx": st.column_config.NumberColumn(
                f"Δ{x_symbol}",
                min_value=0.0
            ),
            "dy": st.column_config.NumberColumn(
                f"Δ{y_symbol}",
                min_value=0.0
            )
        },
        key=f"{key}_editor"
    )

    dataset = ExperimentalDataset(
        title=title,
        x_variable=Variable(
            x_name, x_symbol, x_unit
        ),
        y_variable=Variable(
            y_name, y_symbol, y_unit
        ),
        measurements=[]
    )

    try:

        for _, row in edited.iterrows():

            if pd.isna(row["x"]) and pd.isna(row["y"]):
                continue

            if pd.isna(row["x"]) or pd.isna(row["y"]):

                st.warning(
                    skill_text("Complete both coordinates "
                    "for every measurement.")
                )
                return None

            dataset.add_measurement(
                float(row["x"]),
                float(row["y"]),
                optional_number(row["dx"]),
                optional_number(row["dy"])
            )

    except ValueError as exc:

        st.error(str(exc))
        return None

    if len(dataset) < 2:

        st.info(skill_text("Enter at least two measurements."))
        return None

    return dataset
