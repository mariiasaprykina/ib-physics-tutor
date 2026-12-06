import streamlit as st

from skills.translations import skill_text


def render_exam_graph_training():

    st.html("""
    <div style="
        background:#202420;
        color:white;
        padding:28px;
        border-radius:20px;
        margin:16px 0;
    ">
        <div style="
            color:#C6F432;
            font-size:12px;
            font-weight:700;
            letter-spacing:2px;
        ">
            SCIENCEHUB / PAPER 1B
        </div>

        <h2 style="color:white;">
            Experimental Data Analysis
        </h2>

        <p style="color:#DCE1D5;">
            Graphs, mathematical transformations,
            uncertainties and scientific reasoning.
        </p>
    </div>
    """)

    st.info(skill_text(
        "Use ready-to-use experimental datasets "
        "to practise scientific skills. "
        "No laboratory experiment is required."
    ))

    with st.expander("Skills covered"):

        st.markdown("""
- Identifying variables
- Graph construction
- Graph linearization
- Best-fit lines
- Gradient and intercept
- Maximum and minimum gradients
- Gradient uncertainty
- Physical units
- Physical interpretation
- Scientific conclusions
        """)

    from skills.data_analysis.renderer import (
        render_graph_analysis
    )

    render_graph_analysis()
