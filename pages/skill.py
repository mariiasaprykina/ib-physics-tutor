from skills.translations import skill_text
import streamlit as st
from html import escape

from skills.registry import get_skill
from skills.translations import (
    skill_text,
    show_english_terms,
)


skill_id = st.session_state.get(
    "selected_skill_id",
    ""
)
skill = get_skill(skill_id)

if not skill:
    st.warning(skill_text("Please select a skill from the Skills Map."))
    st.page_link(
        "pages/exam.py",
        label=skill_text("Physics Skills Map"),
        icon=":material/arrow_back:",
    )
    st.stop()


lang = st.session_state.get("ui_language", "en")


direction = "rtl" if lang == "ar" else "ltr"


def tr(text):
    return escape(skill_text(text))


st.page_link(
    "pages/exam.py",
    label=skill_text("Physics Skills Map"),
    icon=":material/arrow_back:",
)


english_title = ""

if (
    show_english_terms()
    and skill_text(skill["title"]) != skill["title"]
):
    english_title = (
        '<p style="color:#DCE1D5;margin:6px 0">'
        + escape(skill["title"])
        + '</p>'
    )


st.html(f"""
<div dir="{direction}" style="
    background:#202420;
    color:white;
    padding:32px;
    border-radius:20px;
    margin:16px 0;
">
    <div style="
        color:#C6F432;
        font-size:12px;
        font-weight:700;
        letter-spacing:2px;
    ">
        {tr("SCIENCEHUB / PHYSICS SKILLS")}
    </div>

    <p style="color:#DCE1D5;font-size:13px;">
        {escape(skill_id)} ·
        {tr(skill["category"])} /
        {tr(skill["module"])}
    </p>

    <h1 style="
        color:white!important;
        font-size:2.5rem;
        margin:12px 0;
    ">
        {tr(skill["title"])}
    </h1>

    {english_title}

    <small style="color:#DCE1D5;">
        IB Physics · SL &amp; HL
    </small>
</div>
""")


learn, explore, practice, assessment = st.tabs([
    skill_text("Learn"),
    skill_text("Explore"),
    skill_text("Practice"),
    skill_text("Assessment"),
])


from skills.instruments.ruler import render_ruler
from skills.instruments.ruler_lab.component import render_ruler_lab

with learn:
    from skills.learning.renderer import render_learning

    render_learning(skill_id)

with explore:
    if skill_id == "T1.01":
        render_ruler_lab()
    elif skill_id == "T3.27":
        from skills.mathematics.linearisation import (
            render_linearisation_explore
        )

        render_linearisation_explore()

    elif skill_id.startswith("I1."):
        from skills.inquiry.renderer import (
            render_research_lab
        )

        render_research_lab(skill_id)
    else:
        st.info(skill_text(
            "Learning materials · Coming soon"
        ))

with practice:
    if skill_id == "T1.01":
        render_ruler()

    elif skill_id == "T3.27":

        from skills.mathematics.practice_renderer import (
            render_linearisation_practice
        )

        render_linearisation_practice()

    elif skill_id == "I1.01":
        from skills.inquiry.assessment.question_practice import (
            render_question_practice
        )

        render_question_practice()


    elif skill_id == "I1.08":
        from skills.inquiry.assessment.procedure_renderer import (
            render_procedure_practice
        )

        render_procedure_practice()

    elif skill_id in ("I1.05", "I1.06", "I1.07"):
        from skills.inquiry.exercises.variables_renderer import render_variables_practice
        render_variables_practice(skill_id)

    else:
        st.info(skill_text(
            "Learning materials · Coming soon"
        ))

with assessment:
    if skill_id == "T3.27":

        from skills.mathematics.assessment.renderer import (
            render_linearisation_assessment
        )

        render_linearisation_assessment()

    elif skill_id == "T1.01":
        from skills.instruments.ruler_lab.assessment import (
            render_length_assessment
        )

        render_length_assessment()
    else:
        st.info(skill_text(
            "Learning materials · Coming soon"
        ))
