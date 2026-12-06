from skills.translations import skill_text
import json
import random
from pathlib import Path

import streamlit as st

from skills.progress.repository import (
    start_skill_assessment,
    save_assessment_answer,
    complete_skill_assessment
)


ROOT = Path(__file__).parent
KEY = "length_assessment"
SKILL_ID = "T1.01"
VERSION = "2.0"


def load_questions():

    return json.loads(
        (ROOT / "tasks" / "assessment.json")
        .read_text(encoding="utf-8")
    )


def new_assessment():

    questions = load_questions()

    random.shuffle(questions)

    for question in questions:

        options = list(
            enumerate(question["options"])
        )

        random.shuffle(options)

        question["shuffled_options"] = options

    try:

        session_id = start_skill_assessment(
            skill_id=SKILL_ID,
            question_count=len(questions),
            content_version=VERSION
        )

    except Exception as error:

        st.error(skill_text("Could not start assessment."))

        print("Assessment start error:", error)

        return False

    st.session_state[KEY] = {
        "session_id": session_id,
        "questions": questions,
        "position": 0,
        "answers": [],
        "completed": False
    }

    return True


def render_header():

    st.html("""
        <div style="
            background:#202420;
            color:white;
            border-radius:18px;
            padding:26px;
            margin-bottom:16px;
        ">
            <div style="
                color:#C6F432;
                font-size:11px;
                letter-spacing:2px;
                font-weight:700;
            ">
                SCIENCEHUB · INDEPENDENT ASSESSMENT
            </div>

            <h2 style="
                color:white;
                margin:12px 0;
            ">
                Length measurement
            </h2>

            <div style="color:#DCE1D5;">
                IB Physics · SL & HL
            </div>
        </div>
    """)


def render_results(state):

    questions = state["questions"]
    answers = state["answers"]
    total = len(questions)

    if not state["completed"]:

        try:

            complete_skill_assessment(
                state["session_id"],
                finished_early=len(answers) < total
            )

            state["completed"] = True

        except Exception as error:

            st.error(
                skill_text("Your answers are saved, but the "
                "assessment could not be finalised.")
            )

            print("Assessment completion error:", error)

            if st.button("Retry saving results"):
                st.rerun()

            return

    correct = sum(
        answer["correct"]
        for answer in answers
    )

    percentage = 100 * correct / total


    answered = len(answers)
    incorrect = answered - correct
    unanswered = total - answered

    if unanswered:

        st.warning(skill_text("Assessment finished early"))

    else:

        st.success(skill_text("Assessment completed"))

    c1, c2 = st.columns(2)

    c1.metric(
        "Overall score",
        f"{percentage:.1f}%"
    )

    c2.metric(
        "Answer accuracy",
        f"{100 * correct / answered:.1f}%"
        if answered else "—"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Correct", correct)
    c2.metric("Incorrect", incorrect)
    c3.metric("Unanswered", unanswered)

    st.progress(
        answered / total,
        text=f"{answered} of {total} answered"
    )

    st.caption(
        "Your results have been saved "
        "to Student Progress."
    )

    st.divider()

    st.subheader("Review your answers")

    for question, answer in zip(
        questions, answers
    ):

        icon = (
            "✓" if answer["correct"] else "✗"
        )

        with st.expander(
            f"{icon} {question['question']}"
        ):

            st.markdown("**Your answer**")

            st.markdown(
                question["options"][
                    answer["selected"]
                ]
            )

            st.markdown("**Correct answer**")

            st.markdown(
                question["options"][
                    question["correct"]
                ]
            )

            st.info(question["explanation"])

    c1, c2 = st.columns(2)

    with c1:

        if st.button(
            "Try again",
            key="length_assessment_retry",
            width="stretch"
        ):

            if new_assessment():
                st.rerun()

    with c2:

        if st.button(
            "View my progress",
            key="length_assessment_progress",
            type="primary",
            width="stretch"
        ):

            st.switch_page("pages/progress.py")


def render_length_assessment():

    render_header()

    if (
        KEY in st.session_state
        and "session_id" not in st.session_state[KEY]
    ):
        del st.session_state[KEY]

    if KEY not in st.session_state:

        questions = load_questions()

        total = len(questions)

        competencies = len({
            q["competency"]
            for q in questions
        })

        c1, c2, c3 = st.columns(3)

        c1.metric("Questions", total)
        c2.metric("Competencies", competencies)
        c3.metric("Hints", "None")

        st.markdown("""
        Test your understanding of length measurement,
        scale readings, uncertainty and parallax.

        Feedback will be available after completing
        the assessment.
        """)

        if st.button(
            "Start assessment",
            key="length_assessment_start",
            type="primary",
            width="stretch"
        ):

            if new_assessment():
                st.rerun()

        return

    state = st.session_state[KEY]

    questions = state["questions"]
    position = state["position"]
    answers = state["answers"]

    total = len(questions)

    st.progress(
        position / total,
        text=f"{position} of {total} answered"
    )

    if (
        position >= total
        or state.get("finish_requested")
        or state["completed"]
    ):

        render_results(state)

        return

    if state.get("confirm_finish"):

        st.warning(
            skill_text("Finish assessment early?")
        )

        st.write(
            f"You have answered {position} "
            f"out of {total} questions. "
            f"The remaining {total - position} "
            "questions will be marked as unanswered."
        )

        st.caption(
            "Only submitted answers will be saved. "
            "You cannot continue this attempt "
            "after finishing."
        )

        c1, c2 = st.columns(2)

        with c1:

            if st.button(
                "Finish and view results",
                type="primary",
                key="confirm_early_finish",
                width="stretch"
            ):

                state["finish_requested"] = True

                st.rerun()

        with c2:

            if st.button(
                "Continue assessment",
                key="cancel_early_finish",
                width="stretch"
            ):

                state["confirm_finish"] = False

                st.rerun()

        return

    question = questions[position]

    st.caption(
        f"QUESTION {position + 1} / {total}"
    )

    with st.container(border=True):

        st.markdown(
            f"#### {question['question']}"
        )

        options = question["shuffled_options"]

        selected = st.radio(
            "Select one answer",
            options=[item[0] for item in options],
            format_func=lambda i: question["options"][i],
            index=None,
            key=(
                f"length_answer_"
                f"{state['session_id']}_"
                f"{question['id']}"
            )
        )

        if st.button(
            "Submit answer",
            key="length_assessment_submit",
            type="primary",
            disabled=selected is None,
            width="stretch"
        ):

            try:

                save_assessment_answer(
                    session_id=state["session_id"],
                    skill_id=SKILL_ID,
                    question=question,
                    selected=selected,
                    content_version=VERSION
                )

            except Exception as error:

                st.error(
                    skill_text("Your answer could not be saved. "
                    "Please try again.")
                )

                print("Assessment save error:", error)

                return

            answers.append({
                "question_id": question["id"],
                "competency": question["competency"],
                "selected": selected,
                "correct": selected == question["correct"]
            })

            state["position"] += 1

            st.rerun()

    st.divider()

    if st.button(
        "Finish test early",
        key="length_assessment_finish_early",
        width="stretch"
    ):

        state["confirm_finish"] = True

        st.rerun()

    st.caption(
        "No hints · Feedback after completion"
    )
