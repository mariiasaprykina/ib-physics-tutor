from skills.translations import skill_text

import streamlit as st

from .ui_components import lab_header, lab_block
from .concept_check import render_concept_check


def render_overview():

    lab_header(
        skill_text("Simple Pendulum"),
        skill_text("Explore. Experiment. Analyse. Understand."),
        skill_text("MECHANICS / VIRTUAL LAB 01")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(skill_text("Physics level"), "SL / HL")
    c2.metric(skill_text("Duration"), "45–60 min")
    c3.metric(skill_text("Target trials"), "15")

    lab_block(
        skill_text("Research question"),
        skill_text("How does the length of a simple pendulum "
        "affect its period of oscillation?"),
        "lime"
    )

    c1, c2 = st.columns(2)

    with c1:

        lab_block(
            skill_text("Learning objectives"),
            skill_text("Identify experimental variables.\n"
            "Design a controlled investigation.\n"
            "Collect reliable measurements.\n"
            "Evaluate experimental uncertainties."),
            "purple"
        )

        lab_block(
            skill_text("Experimental skills"),
            skill_text("Use a stopwatch.\n"
            "Count complete oscillations.\n"
            "Repeat measurements.\n"
            "Control experimental conditions."),
            "orange"
        )

    with c2:

        lab_block(
            skill_text("Prior knowledge"),
            skill_text("Oscillatory motion.\n"
            "Period and frequency.\n"
            "Measurement uncertainties.\n"
            "Graphs and gradients."),
            "blue"
        )

        lab_block(
            skill_text("Data analysis"),
            skill_text("Calculate mean values.\n"
            "Linearize experimental data.\n"
            "Determine gradients.\n"
            "Interpret physical relationships."),
            "pink"
        )

    lab_block(
        skill_text("Physical background"),
        skill_text("A simple pendulum consists of a bob "
        "suspended from a fixed support by a light string."),
        "neutral"
    )

    with st.expander(skill_text("Explore the physical model")):

        st.latex(r"T=2\pi\sqrt{\frac{L}{g}}")

        st.markdown(
            skill_text("The small-angle model predicts the "
            "relationship between period and length.")
        )

        st.latex(r"T=\frac{t}{N}")

        st.latex(r"f=\frac{1}{T}")

        st.markdown(skill_text("""
- T — period (s)
- t — total measured time (s)
- N — number of complete oscillations
- L — pendulum length (m)
- g — gravitational acceleration (m/s²)
- f — frequency (Hz)
        """))

        lab_block(
            skill_text("Model assumptions"),
            skill_text("Small angular displacement.\n"
            "Negligible air resistance.\n"
            "Light inextensible string."),
            "yellow"
        )

    lab_block(
        skill_text("Think like a physicist"),
        skill_text("Would a heavier pendulum oscillate more slowly?\n\n"
        "How could you design an experiment to test this?"),
        "purple"
    )

    render_concept_check()


def render_instructions():

    lab_header(
        skill_text("Experimental Instructions"),
        skill_text("Your step-by-step guide to scientific inquiry."),
        skill_text("INVESTIGATION PROCEDURE")
    )

    lab_block(
        skill_text("01 / Equipment"),
        skill_text("Virtual pendulum\n"
        "Adjustable string length\n"
        "Digital stopwatch\n"
        "Oscillation counter\n"
        "Experimental notebook"),
        "neutral"
    )

    c1, c2 = st.columns(2)

    with c1:

        lab_block(
            skill_text("02 / Change"),
            skill_text("Independent variable: length L\n\n"
            "Suggested experimental values:\n"
            "0.20 m\n"
            "0.40 m\n"
            "0.60 m\n"
            "0.80 m\n"
            "1.00 m"),
            "lime"
        )

    with c2:

        lab_block(
            skill_text("03 / Keep constant"),
            skill_text("Initial angle: 10°\n"
            "Bob mass: 0.10 kg\n"
            "Gravity: 9.81 m/s²\n"
            "Oscillations per trial: 10\n"
            "Measurement method"),
            "purple"
        )

    lab_block(
        skill_text("04 / Understand the controls"),
        skill_text("Learn how to operate the virtual equipment "
        "before collecting your measurements."),
        "blue"
    )

    st.table({
        skill_text("Control"): [
            skill_text("Release"),
            skill_text("Pause"),
            skill_text("Reset"),
            skill_text("Start timer"),
            skill_text("Stop timer"),
            skill_text("Reset timer"),
            skill_text("Record measurement"),
            skill_text("Assisted counting")
        ],
        skill_text("Function"): [
            skill_text("Release the pendulum."),
            skill_text("Pause its motion."),
            skill_text("Return to the initial position."),
            skill_text("Start measuring time."),
            skill_text("Stop measuring time."),
            skill_text("Clear the stopwatch."),
            skill_text("Save the completed measurement."),
            skill_text("Display complete oscillations.")
        ]
    })

    lab_block(
        skill_text("05 / Collect measurements"),
        skill_text("1. Set the first length to 0.20 m.\n"
        "2. Set the controlled parameters.\n"
        "3. Release the pendulum.\n"
        "4. Start timing at an identifiable position.\n"
        "5. Count ten complete oscillations.\n"
        "6. Stop timing at the same phase.\n"
        "7. Record the measurement.\n"
        "8. Repeat three times.\n"
        "9. Change the length.\n"
        "10. Repeat for all five lengths."),
        "orange"
    )

    lab_block(
        skill_text("Important"),
        skill_text("Do not pause the pendulum during timing.\n"
        "Do not change controlled variables.\n"
        "Record actual measurements rather than "
        "theoretical predictions."),
        "yellow"
    )

    lab_block(
        skill_text("06 / Process your data"),
        skill_text("Calculate the period of each trial.\n"
        "Calculate the mean period for each length.\n"
        "Estimate measurement uncertainties.\n"
        "Construct an experimental graph.\n"
        "Choose a suitable transformation.\n"
        "Determine the gradient and its uncertainty."),
        "pink"
    )

    lab_block(
        skill_text("07 / Evaluate your investigation"),
        skill_text("Compare your results with your hypothesis.\n"
        "Interpret the physical meaning of the gradient.\n"
        "Identify experimental limitations.\n"
        "Suggest justified improvements.\n"
        "Write an evidence-based conclusion."),
        "lime"
    )

    st.subheader(skill_text("Think before you start"))

    questions = [
        (
            skill_text("Why do we measure several oscillations?"),
            skill_text("Think about relative timing uncertainty.")
        ),
        (
            skill_text("Why should the initial angle remain constant?"),
            skill_text("Consider the assumptions of the physical model.")
        ),
        (
            skill_text("How will you identify one complete oscillation?"),
            skill_text("Think about position and direction of motion.")
        ),
        (
            skill_text("Why do we repeat measurements?"),
            skill_text("Consider variability and reliability.")
        ),
        (
            skill_text("How could you analyse a curved graph?"),
            skill_text("Think about mathematical transformations.")
        )
    ]

    user_id = st.session_state.get(
        "user_id", "local_demo"
    )

    storage_key = f"pendulum_reflections_{user_id}"

    saved = st.session_state.get(storage_key, {})
    answers = {}

    for i, (question, hint) in enumerate(questions):

        lab_block(
            skill_text("Reflection {number}", number=i+1),
            question,
            "purple"
        )

        answers[str(i)] = st.text_area(
            skill_text("Your reasoning"),
            value=saved.get(str(i), ""),
            key=f"pendulum_reflection_{user_id}_{i}"
        )

        with st.expander(skill_text("Need a hint?")):
            st.write(hint)

    if st.button(
        skill_text("Save reflections"),
        type="primary",
        key=f"save_reflections_{user_id}"
    ):

        st.session_state[storage_key] = answers.copy()

        st.success(skill_text("Reflections saved."))
