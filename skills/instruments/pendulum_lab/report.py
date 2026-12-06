from skills.data_analysis.graph_localization import localize_figure
from .localization import planning_label, evaluation_label
from skills.translations import skill_text

from .pdf_panel import render_pdf_panel
from skills.data_analysis.analysis_storage import get_graph_analysis
from skills.data_analysis.dataset_signature import is_analysis_current

from .document_export import (
    build_blank_protocol,
    build_completed_report
)
from .ui_components import lab_header, lab_block

import json
from datetime import datetime, timezone
from dataclasses import asdict

import pandas as pd
import streamlit as st

from .measurements import create_length_period_dataset

from .planning_history import get_assessment_history


REPORT_VERSION = "1.0"


def build_research_report():

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    plan = st.session_state.get(
        f"pendulum_plan_{user_id}", {}
    )

    measurements = st.session_state.get(
        f"pendulum_records_{user_id}", []
    )

    evaluation = st.session_state.get(
        f"pendulum_evaluation_{user_id}", {}
    )

    history = get_assessment_history()

    raw_measurements = [
        {
            **asdict(m),
            "period": m.period,
            "period_uncertainty": m.period_uncertainty
        }
        for m in measurements
    ]

    processed_data = []
    processing_error = None

    if measurements:

        try:

            dataset = create_length_period_dataset(
                measurements
            )

            processed_data = dataset.to_records()

        except ValueError as exc:

            processing_error = str(exc)


    graph_analysis = None
    graph_analysis_status = "not_saved"

    saved_analysis = get_graph_analysis(
        "PENDULUM-01"
    )

    if saved_analysis:

        graph_analysis_status = "outdated"

        if measurements and not processing_error:

            if is_analysis_current(
                dataset, saved_analysis
            ):

                graph_analysis = saved_analysis
                graph_analysis_status = "current"

    return {

        "report_version": REPORT_VERSION,

        "investigation_id": "PENDULUM-01",

        "title": "Simple Pendulum Investigation",

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "planning": plan,

        "raw_measurements": raw_measurements,

        "processed_data": processed_data,

        "processing_error": processing_error,

        "evaluation": evaluation,

        "planning_assessment_history": history,
        "graph_analysis": graph_analysis,
        "graph_analysis_status": graph_analysis_status

    }


def render_research_report():

    lab_header(
        skill_text("Research Report"),
        skill_text("Review and export your investigation."),
        skill_text("SCIENTIFIC INQUIRY / REPORT")
    )

    st.caption(
        skill_text("Review and export your investigation.")
    )

    report = build_research_report()

    sections = {

        "Planning": report["planning"],

        "Raw measurements": report[
            "raw_measurements"
        ],

        "Processed data": report[
            "processed_data"
        ],

        "Conclusion and evaluation": report[
            "evaluation"
        ]

    }

    st.subheader(skill_text("Investigation status"))

    for title, content in sections.items():

        if isinstance(content, dict):

            filled = sum(
                bool(str(value).strip())
                for value in content.values()
            )

            target = (
                7 if title == "Planning" else 8
            )

            st.write(
                skill_text(
                    "{title}: {filled}/{target} sections",
                    title=skill_text(title),
                    filled=filled,
                    target=target
                )
            )

        elif content:

            st.write(
                skill_text(
                    "{title}: {count} records",
                    title=skill_text(title),
                    count=len(content)
                )
            )

        else:

            st.write(skill_text(
                "{title}: Not started",
                title=skill_text(title)
            ))

    st.divider()

    st.subheader(skill_text("Research plan"))

    if report["planning"]:

        for key, answer in report["planning"].items():

            st.markdown(
                "**" + planning_label(key) + "**"
            )

            st.write(answer or skill_text("Not completed"))

    else:

        st.info(skill_text("No saved research plan."))

    st.subheader(skill_text("Experimental measurements"))

    if report["raw_measurements"]:

        st.dataframe(
            pd.DataFrame(
                report["raw_measurements"]
            ),
            hide_index=True,
            use_container_width=True
        )

    st.subheader(skill_text("Processed data"))

    if report["processing_error"]:

        st.warning(
            report["processing_error"]
        )

    if report["processed_data"]:

        st.dataframe(
            pd.DataFrame(
                report["processed_data"]
            ),
            hide_index=True,
            use_container_width=True
        )


    st.subheader(skill_text("Graph Analysis"))

    graph_status = report.get(
        "graph_analysis_status"
    )

    if graph_status == "current":

        st.success(
            skill_text("Graph analysis saved and ready for export.")
        )

        analysis = report["graph_analysis"]

        st.write(
            skill_text("X-axis transformation:"),
            analysis["x_transformation"]
        )

        st.write(
            skill_text("Y-axis transformation:"),
            analysis["y_transformation"]
        )

        from skills.data_analysis.graph_export import (
            restore_graph
        )

        st.plotly_chart(
            localize_figure(restore_graph(
                analysis["original_graph"]
            )),
            use_container_width=True,
            key="report_original_graph"
        )

        st.plotly_chart(
            localize_figure(restore_graph(
                analysis["selected_graph"]
            )),
            use_container_width=True,
            key="report_transformed_graph"
        )

    elif graph_status == "outdated":

        st.warning(
            skill_text("Measurements have changed. "
            "Return to Data Analysis and save "
            "an updated graph.")
        )

    else:

        st.info(
            skill_text("Complete Data Analysis and save your graphs.")
        )

    st.subheader(skill_text("Conclusion & Evaluation"))

    for key, answer in report["evaluation"].items():

        st.markdown(
            "**" + evaluation_label(key) + "**"
        )

        st.write(answer or skill_text("Not completed"))

    st.divider()

    st.subheader(skill_text("Export investigation"))

    st.download_button(
        skill_text("Download complete investigation (JSON)"),
        data=json.dumps(
            report,
            ensure_ascii=False,
            indent=2
        ),
        file_name="pendulum_research_report.json",
        mime="application/json",
        key="download_pendulum_report"
    )

    if report["raw_measurements"]:

        st.download_button(
            skill_text("Download measurements (CSV)"),
            data=pd.DataFrame(
                report["raw_measurements"]
            ).to_csv(index=False),
            file_name="pendulum_measurements.csv",
            mime="text/csv",
            key="report_download_measurements"
        )


    lab_block(
        skill_text("Laboratory documents"),
        skill_text("Download a blank protocol or export "
        "your recorded investigation as a Word document."),
        "lime"
    )

    c1, c2 = st.columns(2)

    with c1:

        st.download_button(
            skill_text("Download Laboratory Protocol (Word)"),
            data=build_blank_protocol(),
            file_name="pendulum_laboratory_protocol.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key="download_blank_docx"
        )

    with c2:

        st.download_button(
            skill_text("Download Experimental Report (Word)"),
            data=build_completed_report(report),
            file_name="pendulum_experimental_report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key="download_completed_docx"
        )


    st.divider()

    render_pdf_panel(report)
