from skills.translations import skill_text

import streamlit as st
from .ui_components import lab_block


QUESTIONS = [
    (
        "What is one complete oscillation?",
        [
            "Movement between two opposite extreme positions",
            "Return to the same phase of motion",
            "Movement from equilibrium to an extreme"
        ],
        1,
        "One complete oscillation returns the pendulum "
        "to the same position and direction of motion."
    ),
    (
        "Which variable should be changed?",
        [
            "Bob mass",
            "Gravitational acceleration",
            "Pendulum length"
        ],
        2,
        "Length is the independent variable."
    ),
    (
        "Why should the initial angle remain constant?",
        [
            "To ensure a controlled comparison",
            "To eliminate gravity",
            "To increase the mass"
        ],
        0,
        "Changing the amplitude may affect the period."
    ),
    (
        "Why measure ten oscillations instead of one?",
        [
            "To increase the period",
            "To reduce relative timing uncertainty",
            "To eliminate all systematic errors"
        ],
        1,
        "Measuring a longer interval reduces relative "
        "timing uncertainty for comparable absolute uncertainty."
    ),
    (
        "Ten oscillations take 16 seconds. What is the period?",
        ["160 s", "0.625 s", "1.6 s"],
        2,
        "T = t/N = 16/10 = 1.6 s."
    ),
    (
        "What happens to the period when length increases?",
        [
            "It increases",
            "It decreases",
            "It remains constant"
        ],
        0,
        "The small-angle model predicts that the period "
        "is proportional to the square root of length."
    ),
    (
        "Why repeat measurements?",
        [
            "To change the independent variable",
            "To estimate measurement variability",
            "To eliminate gravitational acceleration"
        ],
        1,
        "Repeated measurements help estimate variability "
        "and improve the reliability of the mean."
    )
]


def render_concept_check():

    lab_block(
        skill_text("Concept Check"),
        skill_text("Test your understanding before starting "
        "the investigation."),
        "purple"
    )

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    result_key = f"pendulum_concept_result_{user_id}"
    history_key = f"pendulum_concept_history_{user_id}"

    answers = []

    with st.form(f"pendulum_concept_{user_id}"):

        for i, (question, options, correct, explanation) in enumerate(QUESTIONS):

            answer = st.radio(
                f"{i + 1}. {skill_text(question)}",
                options=list(range(len(options))),
                format_func=lambda j, opts=options: skill_text(opts[j]),
                index=None,
                key=f"pendulum_question_{user_id}_{i}"
            )

            answers.append(answer)

        submitted = st.form_submit_button(
            skill_text("Check my understanding"),
            type="primary"
        )

    if submitted:

        if any(a is None for a in answers):

            st.warning(skill_text("Please answer all questions."))

        else:

            results = [
                {
                    "question_id": f"PEND-C{i+1:02d}",
                    "selected": answer,
                    "correct": answer == QUESTIONS[i][2]
                }
                for i, answer in enumerate(answers)
            ]

            st.session_state[result_key] = results

            history = st.session_state.get(
                history_key, []
            )

            history.append(results)

            st.session_state[history_key] = history

    results = st.session_state.get(result_key)

    if results:

        score = sum(r["correct"] for r in results)

        st.metric(
            skill_text("Concept Check"),
            f"{score}/{len(QUESTIONS)}"
        )

        st.progress(score / len(QUESTIONS))

        for i, result in enumerate(results):

            question, options, correct, explanation = QUESTIONS[i]

            lab_block(
                skill_text("Correct") if result["correct"] else skill_text("Review this concept"),
                skill_text(question) + "\n\n"
                + skill_text("Correct answer: {answer}", answer=skill_text(options[correct]))
                + "\n\n" + skill_text(explanation),
                "lime" if result["correct"] else "orange"
            )

        st.caption(skill_text("Feedback refers to your latest submitted answers."))
