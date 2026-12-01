import os
import streamlit as st

from skills.translations import skill_text
from translations import get_language_instruction

from skills.inquiry.assessment.engine import (
    evaluate_submission,
    load_assessment_resources
)

from skills.inquiry.assessment.universal_repository import (
    save_inquiry_assessment,
    get_inquiry_assessments
)

from skills.inquiry.assessment.result_renderer import (
    render_inquiry_result
)

from skills.inquiry.assessment.renderer import LANGUAGES

from skills.inquiry.tutor.renderer import (
    render_inquiry_tutor
)

from skills.instruments.ruler_lab.investigation_repository import (
    create_investigation,
    get_investigation
)


def render_procedure_practice():

    skill_id = "I1.08"
    experiment_id = "LEN-RULER-01"

    user_id = st.session_state.get("user_id")

    if not user_id:
        return

    prefix = f"procedure_practice_{user_id}"

    definition, rubric, scenario = (
        load_assessment_resources(
            skill_id,
            experiment_id
        )
    )

    st.subheader(
        skill_text("Designing experimental procedures")
    )

    st.caption(
        skill_text("Scientific inquiry practice")
    )

    st.markdown(
        "### " + skill_text("Research question")
    )

    st.info(
        skill_text(scenario["research_question"])
    )

    st.markdown(
        "### " + skill_text("Your task")
    )

    st.write(
        skill_text(scenario["student_task"])
    )

    with st.expander(
        skill_text("Available equipment")
    ):
        for item in scenario["available_equipment"]:
            st.write(skill_text(item))

    with st.expander(
        skill_text("Experimental constraints")
    ):
        for item in scenario["model_constraints"]:
            st.write(skill_text(item))

    active_key = f"{prefix}_active"

    if active_key not in st.session_state:

        if st.button(
            skill_text("Start practice"),
            key=f"{prefix}_start"
        ):
            try:
                row = create_investigation()

                st.session_state[active_key] = row["id"]

                st.rerun()

            except Exception:
                st.error(
                    skill_text("Could not start practice.")
                )

        return

    investigation_id = st.session_state[active_key]

    investigation = get_investigation(
        investigation_id
    )

    if not investigation:
        st.session_state.pop(active_key, None)
        st.rerun()

    if investigation["status"] == "completed":
        st.session_state.pop(active_key, None)
        st.rerun()

    instance = f"{prefix}_{investigation_id}"

    history = get_inquiry_assessments(
        investigation_id=investigation_id,
        skill_id=skill_id
    )

    latest = history[-1] if history else None

    pending_key = f"{instance}_pending"

    draft = st.text_area(
        skill_text("Your experimental procedure"),
        value=latest["submission"] if latest else "",
        height=240,
        max_chars=4000,
        key=f"{instance}_draft",
        disabled=bool(
            st.session_state.get(pending_key)
        )
    )

    render_inquiry_tutor(
        skill_id=skill_id,
        context={
            "research_question": scenario["research_question"],
            "student_task": scenario["student_task"],
            "available_equipment": scenario["available_equipment"],
            "model_constraints": scenario["model_constraints"],
            "parameter_ranges": scenario["parameter_ranges"]
        },
        instance_id=investigation_id,
        draft=draft
    )

    pending = st.session_state.get(pending_key)

    if pending:

        if st.button(
            skill_text("Retry saving"),
            key=f"{instance}_retry"
        ):
            try:
                save_inquiry_assessment(
                    investigation_id,
                    pending
                )

                st.session_state.pop(pending_key, None)
                st.rerun()

            except Exception:
                st.error(
                    skill_text("Could not save assessment.")
                )

    elif st.button(
        skill_text("Evaluate procedure"),
        type="primary",
        key=f"{instance}_evaluate"
    ):

        if not draft.strip():

            st.warning(
                skill_text("Please write your procedure.")
            )

        elif latest and latest["submission"] == draft.strip():

            st.info(
                skill_text("Revise your answer first.")
            )

        else:

            try:

                api_key = (
                    os.getenv("OPENAI_API_KEY")
                    or st.secrets.get("OPENAI_API_KEY")
                )

                if not api_key:
                    raise RuntimeError("API key missing")

                language_code = st.session_state.get(
                    "ai_language", "auto"
                )

                if language_code == "auto":
                    language_code = st.session_state.get(
                        "ui_language", "en"
                    )

                language = LANGUAGES.get(
                    language_code,
                    "English"
                )

                with st.spinner(
                    skill_text("Evaluating procedure...")
                ):

                    result = evaluate_submission(
                        skill_id=skill_id,
                        experiment_id=experiment_id,
                        submission=draft.strip(),
                        api_key=api_key,
                        language=language
                    )

                    st.session_state[pending_key] = result

                    save_inquiry_assessment(
                        investigation_id,
                        result
                    )

                    st.session_state.pop(pending_key, None)

                st.rerun()

            except Exception as exc:

                st.error(
                    skill_text(
                        "Assessment could not be completed."
                    )
                )

                print(
                    "Procedure assessment:",
                    type(exc).__name__
                )

    if latest:

        st.markdown(
            "### " + skill_text("Latest feedback")
        )

        render_inquiry_result(latest)

        st.markdown(
            "### " + skill_text("Assessment history")
        )

        for index, row in reversed(
            list(enumerate(history, start=1))
        ):

            with st.expander(
                f"{skill_text('Attempt')} {index} · "
                f"{row['total_score']}/"
                f"{row['maximum_score']}"
            ):

                st.text(row["submission"])
                render_inquiry_result(row)

    if st.button(
        skill_text("New practice session"),
        key=f"{instance}_new",
        disabled=bool(
            st.session_state.get(pending_key)
        )
    ):

        st.session_state.pop(active_key, None)
        st.rerun()

    st.caption(
        skill_text(
            "Formative assessment. Not an official IB grade."
        )
    )
