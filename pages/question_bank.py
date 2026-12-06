from skills.translations import skill_text
from skills.physics_topics import get_topic_name
from skills.ui_localization import localized_option
import random
import streamlit as st

from tool_panel import learning_workspace

from question_bank.grading import (
    start_test,
    get_test_question,
    submit_answer,
    get_bank_availability,
    get_attempt_state,
    get_test_results
)


LANGUAGES = {
    "English": "en",
    "Slovenčina": "sk",
    "Українська": "uk",
    "Русский": "ru"
}

TOPICS = {
    "A.1": "Kinematics",
    "A.2": "Forces and momentum",
    "A.3": "Work, energy and power",
    "A.4": "Rigid body mechanics",
    "A.5": "Galilean and special relativity",
    "B.1": "Thermal energy transfers",
    "B.2": "Greenhouse effect",
    "B.3": "Gas laws",
    "B.4": "Thermodynamics",
    "B.5": "Current and circuits",
    "C.1": "Simple harmonic motion",
    "C.2": "Wave model",
    "C.3": "Wave phenomena",
    "C.4": "Standing waves and resonance",
    "C.5": "Doppler effect",
    "D.1": "Gravitational fields",
    "D.2": "Electric and magnetic fields",
    "D.3": "Motion in electromagnetic fields",
    "D.4": "Induction",
    "E.1": "Structure of the atom",
    "E.2": "Quantum physics",
    "E.3": "Radioactive decay",
    "E.4": "Fission",
    "E.5": "Fusion and stars"
}


DEFAULTS = {
    "qb_attempt": None,
    "qb_feedback": None,
    "qb_question": None,
    "qb_results": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_test():
    for key in DEFAULTS:
        st.session_state[key] = None

    st.session_state.question_bank_active_tool = None
    st.session_state.question_bank_expanded_tool = False


def show_results(attempt):

    st.success(skill_text("Test completed!"))

    try:
        if st.session_state.qb_results is None:
            st.session_state.qb_results = get_test_results(
                attempt["attempt_id"]
            )

        results = st.session_state.qb_results

        percentage = float(
            results.get("percentage") or 0
        )

        st.subheader(skill_text("Your results"))

        st.metric(
            skill_text("Score"),
            f"{percentage:.1f}%"
        )

        st.progress(
            min(max(percentage / 100, 0), 1)
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            skill_text("Questions"),
            results["total"]
        )

        c2.metric(
            skill_text("Correct"),
            results["correct"]
        )

        c3.metric(
            skill_text("Incorrect"),
            results["incorrect"]
        )

        if percentage == 100:
            st.success(
                skill_text("Excellent! All answers are correct.")
            )

        elif percentage >= 70:
            st.info(
                skill_text("Review your mistakes to strengthen "
                "your understanding.")
            )

        else:
            st.info(
                skill_text("Review the main concepts and practise "
                "this topic again.")
            )

    except Exception as e:
        st.error(f"Could not load results: {e}")

        if st.button(skill_text("Retry loading results"), key="qb_retry_results"):
            st.session_state.qb_results = None
            st.rerun()

        return

    if st.button(
        skill_text("Start another test"),
        key="qb_restart_test",
        type="primary",
        use_container_width=True
    ):
        reset_test()
        st.rerun()


def show_test_setup():

    level = st.session_state.get(
        "physics_level", "SL"
    )

    st.caption(f"Physics level: {level}")

    language = st.selectbox(
        skill_text("Question language"),
        list(LANGUAGES.keys()),
        key="qb_question_language"
    )

    language_code = LANGUAGES[language]

    try:
        availability = get_bank_availability(
            level,
            language_code
        )

    except Exception as e:
        st.error(
            f"Could not load available questions: {e}"
        )
        return

    available_topics = {
        code: int(count)
        for code, count in availability.items()
        if int(count) > 0
    }

    if not available_topics:
        st.info(
            skill_text("No questions are available "
            "for this level and language yet.")
        )
        return

    topic = st.selectbox(
        skill_text("Select topic"),
        sorted(available_topics.keys()),
        key="qb_topic_selector",
        format_func=lambda code: (
            f"{code} "
            f"{get_topic_name(code, fallback=TOPICS.get(code, code))} "
            f"({skill_text('{count} questions', count=available_topics[code])})"
        )
    )

    available_count = available_topics[topic]

    st.caption(
        f"{available_count} questions available"
    )

    mode = st.radio(
        skill_text("Practice mode"),
        ["Learning mode", "Exam mode"],
        format_func=localized_option,
        key="qb_practice_mode"
    )

    if mode == "Learning mode":
        st.info(
            skill_text("Receive feedback after each answer.")
        )

    else:
        st.info(
            skill_text("Results are shown only after "
            "completing the test.")
        )

    max_count = min(available_count, 50)

    if max_count == 1:
        count = 1
        st.caption(skill_text("Number of questions: 1"))

    else:
        count = st.slider(
            skill_text("Number of questions"),
            min_value=1,
            max_value=max_count,
            value=min(10, max_count),
            key=f"qb_count_{level}_{language_code}_{topic}"
        )

    st.caption(
        skill_text("Answer options are shuffled automatically.")
    )

    if st.button(
        skill_text("Start test"),
        key="qb_start_test",
        type="primary",
        use_container_width=True
    ):

        try:
            new_attempt = start_test(
                topic=topic,
                level=level,
                language=language_code,
                mode=(
                    "learning"
                    if mode == "Learning mode"
                    else "exam"
                ),
                count=count
            )

            st.session_state.qb_attempt = new_attempt
            st.session_state.qb_feedback = None
            st.session_state.qb_question = None
            st.session_state.qb_results = None

            st.rerun()

        except Exception as e:
            st.error(
                f"Could not start test: {e}"
            )


def show_feedback(attempt, feedback):

    if attempt["mode"] == "learning":

        if feedback.get("is_correct"):
            st.success(skill_text("Correct answer!"))

        else:
            st.error(skill_text("Not quite right."))

            st.markdown(skill_text("### Learn with AI Tutor"))

            st.caption(
                skill_text("Understand the concept before "
                "trying another question.")
            )

            st.button(
                skill_text("Learn with AI Tutor"),
                key="qb_learn_with_tutor",
                disabled=True,
                use_container_width=True
            )

            st.caption(
                skill_text("AI Tutor integration coming next.")
            )

    else:
        st.success(skill_text("Answer saved."))

    completed = (
        feedback.get("completed")
        or attempt["current_position"]
        >= attempt["question_count"]
    )

    if completed:
        button_label = "View results"
    else:
        button_label = "Next question"

    if st.button(
        skill_text(button_label),
        key="qb_continue_question",
        type="primary",
        use_container_width=True
    ):
        st.session_state.qb_feedback = None
        st.session_state.qb_question = None
        st.rerun()


def show_question(attempt):

    position = attempt["current_position"]
    total = attempt["question_count"]

    question_id = attempt["question_ids"][position]

    try:
        question = st.session_state.qb_question

        if (
            question is None
            or question["id"] != question_id
        ):

            question = get_test_question(
                question_id,
                attempt["language"]
            )

            st.session_state.qb_question = question

        st.subheader(
            f"Question {position + 1} of {total}"
        )

        st.markdown(question["question_text"])

        options = list(question["options"])

        # Stable random order for this attempt
        # and this question.

        seed = (
            f"{attempt['attempt_id']}:"
            f"{question_id}"
        )

        rng = random.Random(seed)
        rng.shuffle(options)

        option_labels = {
            option["id"]: option["text"]
            for option in options
        }

        selected = st.radio(
            skill_text("Select your answer"),
            options=list(option_labels.keys()),
            format_func=lambda x: option_labels[x],
            index=None,
            key=(
                f"qb_{attempt['attempt_id']}_"
                f"{question_id}"
            )
        )

        if st.button(
            skill_text("Submit answer"),
            key="qb_submit_answer",
            type="primary",
            disabled=selected is None,
            use_container_width=True
        ):

            result = submit_answer(
                attempt_id=attempt["attempt_id"],
                question_id=question_id,
                selected_answer=[selected]
            )

            st.session_state.qb_feedback = result

            st.session_state.qb_attempt[
                "current_position"
            ] = result["current_position"]

            st.rerun()

    except Exception as e:
        st.error(f"Question Bank error: {e}")


attempt = st.session_state.qb_attempt

if attempt is not None:
    try:
        server_attempt = get_attempt_state(
            attempt["attempt_id"]
        )

        if (
            server_attempt["current_position"]
            != attempt["current_position"]
        ):
            st.session_state.qb_question = None
            st.session_state.qb_feedback = None

        st.session_state.qb_attempt = server_attempt
        attempt = server_attempt

    except Exception as e:
        st.error(f"Could not synchronize test: {e}")
        st.stop()

feedback = st.session_state.qb_feedback

board_id = "question_bank_general"

if attempt is not None:

    position = attempt["current_position"]
    question_ids = attempt["question_ids"]

    board_position = (
        position - 1
        if feedback is not None
        else position
    )

    if 0 <= board_position < len(question_ids):

        board_question_id = question_ids[
            board_position
        ]

        board_id = (
            f"question_bank:"
            f"{attempt['attempt_id']}:"
            f"{board_question_id}"
        )


with learning_workspace(
    page="question_bank",
    board_id=board_id,
    allow_simulations=(
        attempt is not None
        and attempt["mode"] == "learning"
    )
):

    st.title(skill_text("Question Bank"))

    st.markdown(
        skill_text("Practice physics, identify knowledge gaps "
        "and improve your understanding.")
    )

    if attempt is None:

        show_test_setup()

    else:

        total = attempt["question_count"]
        position = attempt["current_position"]

        topic = attempt["topic"]

        st.caption(
            f"{topic} {TOPICS.get(topic, '')} · "
            f"{attempt['level']} · "
            f"{attempt['language'].upper()}"
        )

        st.progress(
            min(position / max(total, 1), 1.0)
        )

        st.caption(
            f"Answered: {position} / {total}"
        )

        if feedback is not None:

            show_feedback(attempt, feedback)

        elif position >= total:

            show_results(attempt)

        else:

            show_question(attempt)
