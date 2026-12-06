from skills.translations import skill_text
from skills.instruments.pendulum_lab.report import render_research_report

from skills.instruments.pendulum_lab.experiment_guide import render_experiment_guide

import streamlit as st

from skills.instruments.pendulum_lab.renderer import (
    render_pendulum_lab
)

from skills.instruments.pendulum_lab.instructions import (
    render_overview,
    render_instructions
)

from skills.instruments.pendulum_lab.planning import (
    render_planning
)

from skills.instruments.pendulum_lab.data_analysis import (
    render_pendulum_data_analysis
)

from skills.instruments.pendulum_lab.evaluation import (
    render_evaluation
)


st.title(skill_text("Virtual Physics Laboratory"))

st.caption(
    skill_text("Develop experimental and scientific inquiry skills.")
)

section = st.radio(
    skill_text("Investigation stage"),
    [
        "Overview",
        "Instructions",
        "Planning",
        "Experiment",
        "Data Analysis",
        "Conclusion & Evaluation",
        "Research Report"
    ],
    horizontal=True,
    format_func=skill_text,
    key="pendulum_active_section"
)

st.divider()

if section == "Overview":
    render_overview()

elif section == "Instructions":
    render_instructions()

elif section == "Planning":
    render_planning()

elif section == "Experiment":
    render_experiment_guide()
    st.divider()
    render_pendulum_lab()

elif section == "Data Analysis":
    render_pendulum_data_analysis()

elif section == "Conclusion & Evaluation":
    render_evaluation()


elif section == "Research Report":
    render_research_report()
