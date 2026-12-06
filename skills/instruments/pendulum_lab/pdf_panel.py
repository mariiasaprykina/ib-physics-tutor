from skills.translations import skill_text
import hashlib
import streamlit as st

from .document_export import (
    build_blank_protocol,
    build_completed_report
)

from skills.instruments.shared.pdf_export import (
    convert_docx_to_pdf,
    pdf_export_available
)


def render_pdf_panel(report):

    st.subheader("PDF documents")

    if not pdf_export_available():

        st.info(
            skill_text("PDF export is not available on this server. "
            "Word documents remain available.")
        )

        return

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    options = [
        (
            "blank",
            "Laboratory Protocol",
            "pendulum_laboratory_protocol.pdf"
        ),
        (
            "completed",
            "Experimental Report",
            "pendulum_experimental_report.pdf"
        )
    ]

    columns = st.columns(2)

    for column, option in zip(columns, options):

        kind, title, filename = option

        storage_key = (
            f"pendulum_pdf_{user_id}_{kind}"
        )

        with column:

            st.markdown(f"**{title}**")

            if kind == "blank":

                st.caption(
                    "Instructions, questions and empty tables."
                )

            else:

                st.caption(
                    "Your measurements, graphs and conclusions."
                )

            import json

            source = (
                {"protocol_version": "1.0"}
                if kind == "blank"
                else {
                    key: value
                    for key, value in report.items()
                    if key not in (
                        "created_at",
                        "planning_assessment_history"
                    )
                }
            )

            signature = hashlib.sha256(
                json.dumps(
                    source,
                    sort_keys=True,
                    ensure_ascii=False
                ).encode("utf-8")
            ).hexdigest()

            cached = st.session_state.get(storage_key)

            if cached and cached["signature"] != signature:

                st.session_state.pop(storage_key, None)
                cached = None

            if st.button(
                "Generate PDF",
                key=f"{storage_key}_generate"
            ):

                try:

                    with st.spinner("Preparing PDF..."):

                        document = (
                            build_blank_protocol()
                            if kind == "blank"
                            else build_completed_report(report)
                        )

                        pdf = convert_docx_to_pdf(document)

                        cached = {
                            "signature": signature,
                            "data": pdf
                        }

                        st.session_state[storage_key] = cached

                    st.success(skill_text("PDF ready."))

                except Exception:

                    st.error(
                        skill_text("PDF generation failed. "
                        "Please use the Word export.")
                    )

            if cached:

                st.download_button(
                    "Download PDF",
                    data=cached["data"],
                    file_name=filename,
                    mime="application/pdf",
                    key=f"{storage_key}_download"
                )
