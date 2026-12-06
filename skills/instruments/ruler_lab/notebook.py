from skills.translations import skill_text
import pandas as pd
import streamlit as st
import altair as alt

from skills.progress.explore_repository import (
    get_explore_observations
)


VARIABLES = {
    "x1": "Initial position (mm)",
    "x2": "Final position (mm)",
    "h": "Object thickness (mm)",
    "eyeX": "Observer position (mm)",
    "eyeHeight": "Observer height (mm)",
    "division": "Scale division (mm)",
    "trueLength": "True length (mm)",
    "apparentLength": "Apparent length (mm)",
    "measuredLength": "Measured length (mm)",
    "reading1": "First reading (mm)",
    "reading2": "Second reading (mm)",
    "parallax1": "First edge parallax (mm)",
    "parallax2": "Second edge parallax (mm)",
    "parallaxLengthError": "Parallax length error (mm)",
    "roundingError": "Rounding error (mm)",
    "totalError": "Total error (mm)",
    "readingUncertainty": "Reading rounding bound (mm)",
    "lengthUncertainty": "Length rounding bound (mm)",
    "percentageUncertainty": "Relative rounding bound (%)"
}


MODE_NAMES = {
    "scale": "Scale",
    "parallax": "Parallax",
    "uncertainty": "Uncertainty"
}


def prepare_data(rows):

    records = []

    for row in rows:

        if row["experiment_id"] != "LEN-RULER-01":
            continue

        record = {
            "Observation ID": row["id"],
            "Session": row["session_id"],
            "Date": row["created_at"],
            "Mode": row["mode"],
            "Model version": row["model_version"]
        }

        for key, label in VARIABLES.items():

            record[label] = row["parameters"].get(
                key,
                row["results"].get(key)
            )

        records.append(record)

    return pd.DataFrame(records)


def render_notebook(skill_id="T1.01"):

    st.html("""
        <div style="
            background:#202420;
            color:white;
            border-radius:18px;
            padding:26px;
            margin-top:20px;
        ">
            <div style="
                color:#C6F432;
                font-size:11px;
                font-weight:700;
                letter-spacing:2px;
            ">
                SCIENCEHUB · EXPERIMENTAL NOTEBOOK
            </div>

            <h2 style="color:white;margin:12px 0;">
                My experimental data
            </h2>

            <div style="color:#DCE1D5;">
                Record, analyse and interpret
                your virtual measurements.
            </div>
        </div>
    """)

    try:

        rows = get_explore_observations(skill_id)

    except Exception as exc:

        print("Notebook error:", str(exc))

        st.error(
            skill_text("Experimental observations "
            "could not be loaded.")
        )

        return

    df = prepare_data(rows)

    if df.empty:

        st.info(
            skill_text("No observations yet. "
            "Use Record observation in the "
            "virtual laboratory above.")
        )

        return

    c1, c2, c3 = st.columns(3)

    c1.metric("Observations", len(df))

    c2.metric(
        "Investigated modes",
        f"{df['Mode'].nunique()}/3"
    )

    c3.metric(
        "Exploration sessions",
        df["Session"].nunique()
    )

    st.divider()

    st.markdown("### Experimental data")

    mode = st.selectbox(
        "Experiment mode",
        ["All modes"] + list(MODE_NAMES),
        format_func=lambda value:
            MODE_NAMES.get(value, value),
        key="notebook_mode"
    )

    filtered = df.copy()

    if mode != "All modes":

        filtered = filtered[
            filtered["Mode"] == mode
        ]

    versions = sorted(
        filtered["Model version"].unique()
    )

    if not versions:

        st.info(skill_text("No observations in this mode."))

        return

    version = st.selectbox(
        "Physical model version",
        versions,
        key="notebook_version"
    )

    filtered = filtered[
        filtered["Model version"] == version
    ]

    sessions = sorted(
        filtered["Session"].unique()
    )

    session = st.selectbox(
        "Exploration session",
        ["All sessions"] + sessions,
        format_func=lambda value:
            value if value == "All sessions"
            else value[:8],
        key="notebook_session"
    )

    if session != "All sessions":

        filtered = filtered[
            filtered["Session"] == session
        ]

    if filtered.empty:

        st.info(skill_text("No matching observations."))

        return

    default_columns = [
        "Mode",
        "Object thickness (mm)",
        "Observer height (mm)",
        "Scale division (mm)",
        "True length (mm)",
        "Measured length (mm)",
        "Total error (mm)"
    ]

    available_columns = [
        "Date", "Mode"
    ] + list(VARIABLES.values())

    columns = st.multiselect(
        "Table columns",
        available_columns,
        default=default_columns,
        key="notebook_columns"
    )

    if columns:

        st.dataframe(
            filtered[columns].round(4),
            hide_index=True,
            width="stretch"
        )

    st.caption(
        "All observations are generated "
        "by a virtual physical model."
    )

    st.divider()

    st.markdown("### Graph builder")

    render_graph(filtered)

    st.divider()

    st.markdown("### Export experimental data")

    st.download_button(
        "Download CSV",
        data=filtered.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="sciencehub_length_experiment.csv",
        mime="text/csv",
        width="stretch",
        key="notebook_csv"
    )

    st.caption(
        "The export includes all recorded "
        "parameters and calculated results "
        "for the selected observations."
    )


def render_graph(df):

    numeric_columns = [
        column
        for column in VARIABLES.values()
        if column in df.columns
        and pd.to_numeric(
            df[column], errors="coerce"
        ).notna().any()
    ]

    if len(numeric_columns) < 2:

        st.info(
            skill_text("Not enough numerical variables.")
        )

        return

    c1, c2 = st.columns(2)

    with c1:

        x = st.selectbox(
            "Independent variable — X",
            numeric_columns,
            index=numeric_columns.index(
                "Object thickness (mm)"
            ) if "Object thickness (mm)"
            in numeric_columns else 0,
            key="notebook_x"
        )

    with c2:

        y = st.selectbox(
            "Dependent variable — Y",
            numeric_columns,
            index=numeric_columns.index(
                "Parallax length error (mm)"
            ) if "Parallax length error (mm)"
            in numeric_columns else 1,
            key="notebook_y"
        )

    if x == y:

        st.warning(
            skill_text("Choose two different variables.")
        )

        return

    plot_data = df.copy()

    for column in [x, y]:

        plot_data[column] = pd.to_numeric(
            plot_data[column],
            errors="coerce"
        )

    plot_data = plot_data.dropna(
        subset=[x, y]
    )

    if plot_data.empty:

        st.info(
            skill_text("No valid numerical observations.")
        )

        return

    chart = (
        alt.Chart(plot_data)
        .mark_circle(
            size=90,
            opacity=0.85
        )
        .encode(
            x=alt.X(
                field=x,
                type="quantitative",
                title=x,
                scale=alt.Scale(zero=False)
            ),
            y=alt.Y(
                field=y,
                type="quantitative",
                title=y,
                scale=alt.Scale(zero=False)
            ),
            color=alt.Color(
                "Mode:N",
                scale=alt.Scale(
                    domain=[
                        "scale",
                        "parallax",
                        "uncertainty"
                    ],
                    range=[
                        "#789C20",
                        "#3165A4",
                        "#B86D25"
                    ]
                )
            ),
            tooltip=[
                alt.Tooltip(
                    field=x,
                    type="quantitative",
                    format=".4f"
                ),
                alt.Tooltip(
                    field=y,
                    type="quantitative",
                    format=".4f"
                ),
                "Mode:N"
            ]
        )
        .properties(height=380)
        .interactive()
    )

    st.altair_chart(
        chart,
        use_container_width=True
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Data points",
        len(plot_data)
    )

    c2.metric(
        "Distinct X values",
        plot_data[x].nunique()
    )

    if plot_data[x].nunique() < 2:

        st.warning(
            skill_text("Change the independent variable "
            "and record more observations.")
        )

    controls = [
        "True length (mm)",
        "Initial position (mm)",
        "Final position (mm)",
        "Object thickness (mm)",
        "Observer position (mm)",
        "Observer height (mm)",
        "Scale division (mm)"
    ]

    varying = [
        column for column in controls
        if column not in {x, y}
        and column in plot_data.columns
        and plot_data[column].nunique() > 1
    ]

    if varying:

        st.warning(
            "Other experimental parameters "
            "also vary: "
            + ", ".join(varying)
            + ". Interpret the relationship "
            "with caution."
        )

    if plot_data["Mode"].nunique() > 1:

        st.warning(
            skill_text("The graph combines different "
            "experiment modes.")
        )

    st.caption(
        "Points represent simulated observations. "
        "A relationship on a graph does not "
        "by itself establish causation."
    )
