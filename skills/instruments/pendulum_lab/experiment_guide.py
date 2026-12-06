from skills.translations import skill_text

import streamlit as st


def render_experiment_guide():

    st.subheader(skill_text("Investigation guide"))

    st.info(
        skill_text("Research aim: investigate how the length "
        "of a simple pendulum affects its period.")
    )

    mode = st.radio(
        skill_text("Experimental guidance"),
        ["Guided", "Independent"], format_func=skill_text,
        key="pendulum_experiment_guidance",
        horizontal=True
    )

    if mode == "Independent":

        st.write(
            skill_text("Design your own experimental procedure "
            "and collect sufficient reliable data.")
        )

        return

    c1, c2 = st.columns(2)

    with c1:

        st.markdown(skill_text("#### Change"))

        st.markdown(skill_text("""
- Pendulum length
- 0.20 m
- 0.40 m
- 0.60 m
- 0.80 m
- 1.00 m
        """))

    with c2:

        st.markdown(skill_text("#### Keep constant"))

        st.markdown(skill_text("""
- Initial angle: 10°
- Bob mass: 0.10 kg
- Gravity: 9.81 m/s²
- Oscillations per trial: 10
        """))

    with st.expander(
        skill_text("Step-by-step experimental procedure"),
        expanded=True
    ):

        steps = [
            "Set the first pendulum length to 0.20 m.",
            "Set the controlled parameters.",
            "Release the pendulum.",
            "Start the stopwatch at an identifiable position.",
            "Count ten complete oscillations.",
            "Stop the stopwatch at the same phase.",
            "Record the measured time.",
            "Repeat three times at the same length.",
            "Change the length and repeat the procedure.",
            "Open Data Analysis to process your results."
        ]

        user_id = st.session_state.get(
            "user_id", "local_demo"
        )

        completed = 0

        for i, step in enumerate(steps):

            checked = st.checkbox(
                skill_text(step),
                key=f"pendulum_guide_{user_id}_{i}"
            )

            completed += int(checked)

        st.progress(completed / len(steps))

        st.caption(
            skill_text(
            "Checklist: {completed}/{total}",
            completed=completed,
            total=len(steps)
        )
        )

    st.warning(
        skill_text("Do not change the angle, mass or gravity "
        "between measurements in this investigation.")
    )
