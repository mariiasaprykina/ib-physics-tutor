from skills.instruments.ruler_lab.localization import (
    measurement_label,
    localized_dataframe
)
from skills.translations import skill_text
import pandas as pd
import altair as alt
import streamlit as st

from skills.instruments.ruler_lab.investigation_repository import (
    get_investigation_observations,
    save_investigation
)


def render_research_analysis(investigation):

    investigation_id = investigation["id"]
    prefix = f"analysis_{investigation_id}"

    readonly = investigation["status"] == "completed"

    st.markdown(skill_text('### Stage 3 — Data analysis'))

    try:

        rows = get_investigation_observations(
            investigation_id
        )

    except Exception as exc:

        st.error(skill_text("Could not load research data."))
        print("Research analysis error:", exc)
        return

    records = []

    for row in rows:

        if row.get("mode") != "parallax":
            continue

        p = row["parameters"]
        r = row["results"]

        records.append({
            "Thickness (mm)": p["h"],
            "Observer height (mm)": p["eyeHeight"],
            "Observer position (mm)": p["eyeX"],
            "Initial position (mm)": p["x1"],
            "Final position (mm)": p["x2"],
            "Scale division (mm)": p["division"],
            "True length (mm)": r["trueLength"],
            "Apparent length (mm)": r["apparentLength"],
            "Parallax error (mm)": r["parallaxLengthError"],
            "Model version": row["model_version"]
        })

    if records:

        df = pd.DataFrame(records)

        c1, c2 = st.columns(2)

        c1.metric(skill_text('Observations'), len(df))

        c2.metric(
            skill_text('Distinct thickness values'),
            df["Thickness (mm)"].nunique()
        )

        st.caption(
            skill_text('Simulated observations from the virtual laboratory.')
        )

        st.dataframe(
            localized_dataframe(df.round(4)),
            width="stretch",
            hide_index=True
        )

        chart = (
            alt.Chart(df)
            .mark_circle(size=85)
            .encode(
                x=alt.X(
                    "Thickness (mm):Q",
                    title=measurement_label("Object thickness (mm)")
                ),
                y=alt.Y(
                    "Parallax error (mm):Q",
                    title=measurement_label("Parallax length error (mm)")
                ),
                tooltip=[
    alt.Tooltip(field=col, title=measurement_label(col))
    for col in df.columns
]
            )
            .interactive()
        )

        st.altair_chart(
            chart,
            width="stretch"
        )

        control_columns = [
            "Observer height (mm)",
            "Observer position (mm)",
            "Initial position (mm)",
            "Final position (mm)",
            "Scale division (mm)",
            "True length (mm)",
            "Model version"
        ]

        changed = [
            col for col in control_columns
            if df[col].nunique() > 1
        ]

        if changed:

            st.warning(
                skill_text('The following conditions changed: {parameters}. Consider their influence on your investigation.', parameters=', '.join(measurement_label(value) for value in changed))
            )

        if df["Thickness (mm)"].nunique() < 5:

            st.info(
                skill_text("Try collecting measurements at "
                "five or more distinct thickness values.")
            )

        st.download_button(
            skill_text('Download research data (CSV)'),
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"research_{investigation_id}.csv",
            mime="text/csv",
            key=f"{prefix}_download"
        )

    else:

        st.info(
            skill_text("No observations have been recorded "
            "for this investigation yet.")
        )

    with st.form(f"{prefix}_form"):

        analysis = st.text_area(
            skill_text('Graph analysis'),
            value=investigation.get("graph_analysis") or "",
            placeholder=(
                skill_text('Describe the relationship. Is it linear or nonlinear? Support your answer with data.')
            ),
            height=150,
            disabled=readonly
        )

        st.markdown(skill_text('### Stage 4 — Conclusion'))

        conclusion = st.text_area(
            skill_text('Scientific conclusion'),
            value=investigation.get("conclusion") or "",
            placeholder=(
                skill_text('Answer the research question using numerical evidence. Compare the results with your hypothesis.')
            ),
            height=150,
            disabled=readonly
        )

        st.markdown(skill_text('### Stage 5 — Evaluation'))

        evaluation = st.text_area(
            skill_text('Limitations and improvements'),
            value=investigation.get("evaluation") or "",
            placeholder=(
                skill_text('Identify limitations of the method and the physical model. Suggest specific improvements.')
            ),
            height=150,
            disabled=readonly
        )

        submitted = st.form_submit_button(
            skill_text('Save analysis and conclusion'),
            type="primary",
            disabled=readonly
        )

    if submitted:

        try:

            save_investigation(
                investigation_id,
                {
                    "graph_analysis": analysis.strip(),
                    "conclusion": conclusion.strip(),
                    "evaluation": evaluation.strip()
                }
            )

            st.success(skill_text("Research analysis saved."))

        except Exception as exc:

            st.error(skill_text("Could not save research analysis."))
            print("Research save error:", exc)
