import streamlit as st
from tool_panel import learning_workspace

with learning_workspace(
    page="diagnostic",
    board_id="diagnostic",
    allow_simulations=False
):

    st.title("📝 Diagnostic Assessment")

    st.write(
        "Find out which physics concepts "
        "and problem-solving skills "
        "you should practise first."
    )

    st.info(
        "Diagnostic test is not implemented yet. "
        "We will build it from verified questions "
        "and save attempts to each student account."
    )