from skills.translations import skill_text
import streamlit as st

from skills.inquiry.investigations.registry import (
    INVESTIGATIONS
)

from skills.instruments.ruler_lab.component import (
    render_ruler_lab
)


def render_research_lab(skill_id):

    user_id = st.session_state["user_id"]

    active_key = f"research_lab_{user_id}_{skill_id}"

    active_experiment = st.session_state.get(
        active_key
    )

    st.html("""
    <div style="
        background:#202420;
        color:white;
        padding:28px;
        border-radius:18px;
        margin:12px 0;
    ">
        <div style="
            color:#C6F432;
            font-size:12px;
            font-weight:700;
            letter-spacing:2px;
        ">
            SCIENCEHUB · INQUIRY LAB
        </div>

        <h2 style="color:white;">
            Research Lab
        </h2>

        <p style="color:#DCE1D5;">
            Design, investigate, analyse and evaluate.
        </p>
    </div>
    """)

    if active_experiment:

        if st.button(
            "← Back to investigations",
            key=f"back_research_{skill_id}"
        ):

            st.session_state.pop(active_key, None)
            st.rerun()

        experiment = INVESTIGATIONS.get(
            active_experiment
        )

        if not experiment:
            st.error(skill_text("Investigation not found."))
            return

        if not experiment.get("available", False):
            st.info(skill_text("Coming soon"))
            return

        if skill_id not in experiment.get(
            "inquiry_skills", []
        ):
            st.warning(skill_text("Investigation not linked."))
            return

        st.caption(
            "You are practising scientific inquiry "
            "using a shared virtual laboratory."
        )

        if active_experiment == "LEN-RULER-01":

            render_ruler_lab(guided_only=True)

        else:

            st.info(skill_text("Coming soon"))

        return

    st.markdown("### Select an investigation")

    for experiment_id, experiment in INVESTIGATIONS.items():

        with st.container(border=True):

            st.markdown(
                f"#### {experiment['title']}"
            )

            st.write(experiment["description"])

            st.caption(
                experiment["topic"] + " · SL & HL"
            )

            available = experiment.get(
                "available", False
            )

            relevant = skill_id in experiment.get(
                "inquiry_skills", []
            )

            if available and relevant:

                if st.button(
                    "Open investigation",
                    key=f"open_{skill_id}_{experiment_id}",
                    width="stretch"
                ):

                    st.session_state[
                        active_key
                    ] = experiment_id

                    st.rerun()

            elif not available:

                st.caption("Coming soon")

            else:

                st.caption(
                    "Not linked to this skill yet"
                )
