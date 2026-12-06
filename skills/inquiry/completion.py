from skills.translations import skill_text
import streamlit as st

from skills.inquiry.validation import (
    validate_investigation
)

from skills.instruments.ruler_lab.investigation_repository import (
    get_investigation,
    get_investigation_observations,
    complete_investigation
)


def render_investigation_completion(investigation_id):

    st.markdown("### Investigation progress")

    try:

        investigation = get_investigation(
            investigation_id
        )

        if not investigation:
            st.error(skill_text("Investigation not found."))
            return

        observations = get_investigation_observations(
            investigation_id
        )

        result = validate_investigation(
            investigation,
            observations
        )

    except Exception as exc:

        st.error(skill_text("Could not load investigation progress."))
        print("Investigation progress error:", exc)
        return

    completed = result["completed"]
    total = result["total"]

    st.progress(
        completed / total,
        text=f"{completed} of {total} requirements completed"
    )

    with st.container(border=True):

        for label, passed in result["checks"]:

            if passed:
                st.markdown(f":green[✓] {label}")
            else:
                st.markdown(f":gray[○] {label}")

    st.caption(
        "This checklist measures completeness, "
        "not scientific correctness or IB achievement."
    )

    if investigation["status"] == "completed":

        st.success(skill_text("Investigation completed."))
        return

    if not result["ready"]:

        st.info(
            skill_text("Complete and save all required sections "
            "before finishing the investigation.")
        )

        return

    confirmed = st.checkbox(
        "I have reviewed my data, conclusion and evaluation.",
        key=f"confirm_completion_{investigation_id}"
    )

    if st.button(
        "Complete investigation",
        type="primary",
        disabled=not confirmed,
        key=f"complete_{investigation_id}"
    ):

        try:

            complete_investigation(
                investigation_id
            )

            st.rerun()

        except Exception as exc:

            st.error(skill_text("Could not complete investigation."))
            print("Completion error:", exc)
