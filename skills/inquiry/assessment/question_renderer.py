from skills.translations import skill_text
import os
import streamlit as st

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

from skills.inquiry.assessment.renderer import (
    LANGUAGES
)


def render_research_question_assessment(investigation):

    skill_id = "I1.01"

    investigation_id = investigation["id"]
    experiment_id = investigation["experiment_id"]
    user_id = st.session_state["user_id"]

    prefix = (
        f"research_question_{user_id}_{investigation_id}"
    )

    pending_key = f"{prefix}_pending"

    readonly = investigation["status"] == "completed"

    definition, rubric, scenario = (
        load_assessment_resources(
            skill_id,
            experiment_id
        )
    )

    st.html("""
    <div style="
        background:#202420;
        color:white;
        padding:24px;
        border-radius:16px;
        margin:20px 0;
    ">
        <div style="
            color:#C6F432;
            font-size:12px;
            letter-spacing:2px;
        ">
            SCIENCEHUB · INQUIRY 1.01
        </div>

        <h3 style="color:white;">
            Formulating research questions
        </h3>

        <p style="color:#DCE1D5;">
            Explore, formulate, reflect and improve.
        </p>
    </div>
    """)

    st.markdown("### " + skill_text("Research situation"))

    st.write(skill_text(scenario["student_context"]))

    st.markdown("### " + skill_text("Your task"))

    st.write(skill_text(scenario["student_task"]))

    with st.expander(skill_text("Available variables")):

        for variable in scenario["available_variables"]:
            st.write(skill_text(variable))

    try:

        history = get_inquiry_assessments(
            investigation_id=investigation_id,
            skill_id=skill_id
        )

    except Exception as exc:

        st.error(skill_text("Could not load assessment history."))
        print("Research question history:", type(exc).__name__)
        return

    latest = history[-1] if history else None

    pending = st.session_state.get(pending_key)

    if pending and not readonly:

        st.warning(
            skill_text("An assessment is waiting to be saved.")
        )

        if st.button(
            "Retry saving",
            key=f"{prefix}_retry"
        ):

            try:

                save_inquiry_assessment(
                    investigation_id,
                    pending
                )

                st.session_state.pop(
                    pending_key, None
                )

                st.rerun()

            except Exception as exc:

                st.error(skill_text("Could not save assessment."))
                print("Save error:", type(exc).__name__)

    elif not readonly:

        with st.form(f"{prefix}_form"):

            submission = st.text_area(
                "Your research question",
                value=(
                    latest["submission"]
                    if latest else ""
                ),
                placeholder=(
                    "Write a focused research question..."
                ),
                height=120,
                max_chars=4000,
                key=f"{prefix}_submission"
            )

            submitted = st.form_submit_button(
                "Evaluate research question",
                type="primary"
            )

        if submitted:

            submission = submission.strip()

            if not submission:

                st.warning(
                    skill_text("Please write a research question.")
                )

            elif (
                latest
                and latest["submission"] == submission
            ):

                st.info(
                    skill_text("This version has already been evaluated. "
                    "Revise your question first.")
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
                        "Evaluating your research question..."
                    ):

                        result = evaluate_submission(
                            skill_id=skill_id,
                            experiment_id=experiment_id,
                            submission=submission,
                            api_key=api_key,
                            language=language
                        )

                        st.session_state[pending_key] = result

                        save_inquiry_assessment(
                            investigation_id,
                            result
                        )

                        st.session_state.pop(
                            pending_key, None
                        )

                    st.rerun()

                except Exception as exc:

                    st.error(
                        skill_text("Assessment could not be completed.")
                    )

                    print(
                        "Research question assessment:",
                        type(exc).__name__
                    )


    if not readonly:

        from skills.inquiry.tutor.renderer import (
            render_inquiry_tutor
        )

        render_inquiry_tutor(
            skill_id="I1.01",
            context={
                "student_context": scenario["student_context"],
                "student_task": scenario["student_task"],
                "available_variables": scenario["available_variables"]
            },
            instance_id=investigation_id,
            draft=st.session_state.get(
                f"{prefix}_submission", ""
            )
        )

    if latest:

        st.markdown("### Latest feedback")

        st.text(latest["submission"])

        render_inquiry_result(latest)

        st.markdown("### Assessment history")

        st.metric(
            "Total assessments",
            len(history)
        )

        for index, row in reversed(
            list(enumerate(history, start=1))
        ):

            with st.expander(
                f"Attempt {index} · "
                f"{row['total_score']}/"
                f"{row['maximum_score']}"
            ):

                st.text(row["submission"])

                render_inquiry_result(row)

    st.caption(
        "This activity develops research question "
        "formulation. It does not change the predefined "
        "research question of the laboratory."
    )
