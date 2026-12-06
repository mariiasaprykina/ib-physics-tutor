from skills.translations import skill_text
import os

import pandas as pd
import streamlit as st

from skills.inquiry.assessment.evaluator import (
    evaluate_hypothesis,
    load_rubric
)

from skills.inquiry.assessment.repository import (
    save_hypothesis_assessment,
    get_hypothesis_assessments
)


LANGUAGES = {
    "en": "English",
    "sk": "Slovak",
    "uk": "Ukrainian",
    "ru": "Russian",
    "de": "German",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
    "pl": "Polish",
    "ar": "Arabic",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "pt": "Portuguese",
    "hi": "Hindi"
}


def render_assessment_result(row):

    rubric = load_rubric()

    st.metric(
        "Hypothesis formulation",
        f"{row['total_score']}/{row['maximum_score']}"
    )

    for criterion in rubric["criteria"]:

        key = criterion["id"]
        result = row["criterion_scores"][key]

        score = result["score"]
        maximum = criterion["maximum_score"]

        st.progress(
            score / maximum,
            text=(
                f"{criterion['title']}: "
                f"{score}/{maximum}"
            )
        )

        st.caption(result["feedback"])

        if result.get("evidence"):

            st.caption(
                "Evidence: " + result["evidence"]
            )

    feedback = row["feedback"]

    if feedback.get("strengths"):

        st.markdown("#### Strengths")

        for item in feedback["strengths"]:
            st.write(item)

    if feedback.get("guiding_questions"):

        st.markdown("#### Think about it")

        for question in feedback["guiding_questions"]:
            st.info(question)

    st.caption(
        "AI-generated formative feedback. "
        "Not an official IB grade."
    )


def render_hypothesis_assessment(investigation):

    investigation_id = investigation["id"]
    user_id = st.session_state["user_id"]

    prefix = f"hypothesis_ai_{user_id}_{investigation_id}"

    pending_key = f"{prefix}_pending"

    readonly = investigation["status"] == "completed"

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
            SCIENCEHUB · AI INQUIRY ASSESSMENT
        </div>

        <h3 style="color:white;">
            Hypothesis formulation
        </h3>

        <p style="color:#DCE1D5;">
            Evaluate, reflect and improve your hypothesis.
        </p>
    </div>
    """)

    try:

        history = get_hypothesis_assessments(
            investigation_id
        )

    except Exception as exc:

        st.error(skill_text("Could not load assessment history."))
        print("Hypothesis history error:", type(exc).__name__)
        return

    hypothesis = (
        investigation.get("hypothesis") or ""
    ).strip()

    if hypothesis:

        st.markdown("**Current saved hypothesis**")
        st.text(hypothesis)

    else:

        st.info(
            skill_text("Write and save your hypothesis "
            "in the research plan first.")
        )

    pending = st.session_state.get(pending_key)

    if pending and not readonly:

        st.warning(
            skill_text("An assessment is waiting to be saved.")
        )

        if st.button(
            "Retry saving assessment",
            key=f"{prefix}_retry"
        ):

            try:

                save_hypothesis_assessment(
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

    elif hypothesis and not readonly:

        already_evaluated = bool(
            history
            and history[-1]["submission"] == hypothesis
        )

        if already_evaluated:

            st.caption(
                "This version has already been evaluated. "
                "Revise and save your hypothesis "
                "to request another assessment."
            )

        if st.button(
            "Evaluate hypothesis",
            key=f"{prefix}_evaluate",
            type="primary",
            disabled=already_evaluated
        ):

            try:

                api_key = os.getenv("OPENAI_API_KEY")

                if not api_key:

                    api_key = st.secrets.get(
                        "OPENAI_API_KEY"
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
                    "Evaluating your hypothesis..."
                ):

                    result = evaluate_hypothesis(
                        hypothesis=hypothesis,
                        experiment_id=investigation["experiment_id"],
                        api_key=api_key.strip(),
                        language=language
                    )

                    st.session_state[pending_key] = result

                    save_hypothesis_assessment(
                        investigation_id,
                        result
                    )

                    st.session_state.pop(
                        pending_key, None
                    )

                st.rerun()

            except Exception as exc:

                st.error(
                    skill_text("Assessment could not be completed. "
                    "Please try again.")
                )

                print(
                    "Hypothesis assessment error:",
                    type(exc).__name__
                )

    if not history:
        return

    latest = history[-1]

    st.markdown("### Latest feedback")

    if latest["submission"] != hypothesis:

        st.warning(
            skill_text("This feedback refers to an earlier "
            "version of your hypothesis.")
        )

    render_assessment_result(latest)

    st.markdown("### Assessment history")

    comparable = [
        row for row in history
        if all(
            row.get(field) == latest.get(field)
            for field in [
                "rubric_id",
                "rubric_version",
                "physical_model_version",
                "prompt_version",
                "ai_model",
                "feedback_language"
            ]
        )
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Assessments",
        len(history)
    )

    c2.metric(
        "Latest score",
        f"{latest['total_score']}/"
        f"{latest['maximum_score']}"
    )

    improvement = (
        comparable[-1]["total_score"]
        - comparable[0]["total_score"]
    )

    c3.metric(
        "Score change",
        f"{improvement:+d}"
        if len(comparable) > 1 else "—"
    )

    if len(comparable) > 1:

        df = pd.DataFrame([
            {
                "Attempt": index + 1,
                "Score": row["total_score"]
            }
            for index, row in enumerate(comparable)
        ])

        st.line_chart(
            df.set_index("Attempt")
        )

    st.caption(
        "Score change compares assessments "
        "with matching rubric, model and prompt versions."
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

            st.caption(
                row["created_at"][:19]
            )

            render_assessment_result(row)
