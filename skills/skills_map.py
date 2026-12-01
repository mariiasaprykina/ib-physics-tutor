import streamlit as st
from html import escape

from skills.curriculum import SKILLS_CURRICULUM
from skills.registry import find_skill_id
from skills.translations import (
    skill_text,
    show_english_terms,
)


ICONS = {
    "T1": ":material/straighten:",
    "T2": ":material/devices:",
    "T3": ":material/calculate:",
    "I1": ":material/science:",
    "I2": ":material/monitoring:",
    "I3": ":material/fact_check:",
}


CSS = """
<style>

.sh-directory-hero {
    position: relative;
    overflow: hidden;
    background: #202420;
    color: #FFFFFF;
    padding: 32px;
    border-radius: 20px;
    margin-bottom: 20px;
}

.sh-directory-eyebrow {
    color: #C6F432;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.sh-directory-hero h2 {
    color: #FFFFFF !important;
    font-size: 34px;
    margin: 14px 0 8px;
}

.sh-directory-hero p {
    color: #DCE1D5;
    max-width: 600px;
    font-size: 15px;
}

.sh-directory-metrics {
    display: flex;
    flex-wrap: wrap;
    gap: 42px;
    margin-top: 24px;
}

.sh-directory-metric strong {
    display: block;
    font-size: 30px;
    color: #C6F432;
}

.sh-directory-metric span {
    font-size: 12px;
    color: #DCE1D5;
}

.sh-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 18px;
}

.sh-card-code {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: #E9F3D5;
    color: #425C24;
    border-radius: 12px;
    width: 52px;
    height: 52px;
    font-size: 20px;
    font-weight: 700;
}

.sh-card-tag {
    font-size: 10px;
    letter-spacing: 1.5px;
    color: #687064;
    font-weight: 600;
}

.sh-card-title {
    font-size: 20px;
    font-weight: 700;
    color: #202420;
    line-height: 1.3;
}

.sh-card-english {
    color: #687064;
    font-size: 12px;
    margin-top: 5px;
}

.sh-card-description {
    font-size: 13px;
    color: #687064;
    line-height: 1.6;
    margin-top: 12px;
}

.sh-card-body {
    min-height: 130px;
}

.sh-card-footer {
    border-top: 1px solid #E1E5DA;
    padding-top: 12px;
    color: #687064;
    font-size: 12px;
    margin-top: 16px;
}

.st-key-skills_directory
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}

.st-key-skills_directory
.stButton button {
    border-radius: 9px;
    min-height: 44px;
    border-color: #DCE1D5;
}

.st-key-skills_directory
.stButton button:hover {
    background: #E9F3D5;
    border-color: #9ABF39;
    color: #202420;
}

.sh-module-number {
    font-size: 12px;
    color: #687064;
    letter-spacing: 1px;
    font-weight: 600;
}

.sh-module-title {
    font-size: 19px;
    font-weight: 700;
    color: #202420;
    margin: 8px 0;
}


.st-key-skills_directory
[class*="st-key-open_skill_"] button {
    justify-content: flex-start;
    text-align: start;
    font-size: 17px;
    font-weight: 600;
    min-height: 54px;
    background: #FFFFFF;
    color: #202420;
    border: 1px solid transparent;
    padding: 12px 16px;
    transition: all 0.18s ease;
}

.st-key-skills_directory
[class*="st-key-open_skill_"] button:hover {
    background: #E9F3D5;
    border-color: #9ABF39;
    color: #425C24;
}

</style>
"""


def tr(text):
    return escape(skill_text(text))


def label(text):

    translated = skill_text(text)

    if (
        show_english_terms()
        and translated != text
    ):
        return f"{translated} — {text}"

    return translated


def english_term(text):

    if (
        show_english_terms()
        and skill_text(text) != text
    ):
        return (
            '<div class="sh-card-english">'
            + escape(text)
            + '</div>'
        )

    return ""


def group_total(group):

    return sum(
        len(items)
        for items in group["modules"].values()
    )


def open_category(category_id):

    st.session_state.skills_category = category_id
    st.session_state.skills_module = None


def open_module(module):

    st.session_state.skills_module = module


def back_to_categories():

    st.session_state.skills_category = None
    st.session_state.skills_module = None


def back_to_modules():

    st.session_state.skills_module = None


def render_hero():

    categories = len(SKILLS_CURRICULUM)

    modules = sum(
        len(group["modules"])
        for group in SKILLS_CURRICULUM
    )

    skills = sum(
        group_total(group)
        for group in SKILLS_CURRICULUM
    )

    st.html(f"""
    <div class="sh-directory-hero">

        <div class="sh-directory-eyebrow">
            SCIENCEHUB. / IB PHYSICS
        </div>

        <h2>{tr("Physics Skills Map")}</h2>

        <p>
            {tr("Explore the practical, mathematical and scientific skills used in IB Physics.")}
        </p>

        <div class="sh-directory-metrics">

            <div class="sh-directory-metric">
                <strong>{categories}</strong>
                <span>{tr("Categories")}</span>
            </div>

            <div class="sh-directory-metric">
                <strong>{modules}</strong>
                <span>{tr("Modules")}</span>
            </div>

            <div class="sh-directory-metric">
                <strong>{skills}</strong>
                <span>{tr("Skills")}</span>
            </div>

        </div>
    </div>
    """)


def render_category_card(group):

    group_id = group["id"]

    section = (
        "TOOLS"
        if group_id.startswith("T")
        else "INQUIRY PROCESS"
    )

    preview = " · ".join(
        tr(module)
        for module in list(group["modules"])[:3]
    )

    with st.container(border=True):

        st.html(f"""
        <div class="sh-card-top">

            <div class="sh-card-code">
                {escape(group_id)}
            </div>

            <div class="sh-card-tag">
                {tr(section)}
            </div>

        </div>

        <div class="sh-card-body">

            <div class="sh-card-title">
                {tr(group["title"])}
            </div>

            {english_term(group["title"])}

            <div class="sh-card-description">
                {preview}
            </div>

        </div>

        <div class="sh-card-footer">
            {len(group["modules"])}
            {tr("modules")}
            ·
            {group_total(group)}
            {tr("skills")}
        </div>
        """)

        st.button(
            skill_text("Modules") + " →",
            icon=ICONS.get(group_id),
            key=f"category_{group_id}",
            width="stretch",
            on_click=open_category,
            args=(group_id,),
        )


def render_categories():

    options = {
        "all": skill_text("Categories"),
        "T": skill_text("TOOLS"),
        "I": skill_text("INQUIRY PROCESS"),
    }

    selected = st.segmented_control(
        skill_text("Categories"),
        options=list(options),
        format_func=lambda value: options[value],
        default="all",
        key="skills_category_filter",
        label_visibility="collapsed",
    )

    selected = selected or "all"

    groups = [
        group
        for group in SKILLS_CURRICULUM
        if selected == "all"
        or group["id"].startswith(selected)
    ]

    for start in range(0, len(groups), 2):

        columns = st.columns(2, gap="medium")

        for column, group in zip(
            columns,
            groups[start:start + 2]
        ):

            with column:
                render_category_card(group)


def render_modules(group):

    st.button(
        skill_text("Categories"),
        icon=":material/arrow_back:",
        key="back_categories",
        on_click=back_to_categories,
    )

    st.caption(group["id"])

    st.subheader(label(group["title"]))

    st.caption(
        f'{len(group["modules"])} '
        + skill_text("modules")
        + " · "
        + str(group_total(group))
        + " "
        + skill_text("skills")
    )

    for number, (module, skills) in enumerate(
        group["modules"].items(),
        start=1
    ):

        with st.container(border=True):

            left, right = st.columns([4, 1])

            with left:

                st.html(f"""
                <div class="sh-module-number">
                    MODULE {number:02d}
                </div>

                <div class="sh-module-title">
                    {tr(module)}
                </div>

                {english_term(module)}

                <div class="sh-card-description">
                    {len(skills)} {tr("skills")}
                </div>
                """)

            with right:

                st.button(
                    skill_text("Skills") + " →",
                    key=f'module_{group["id"]}_{number}',
                    width="stretch",
                    on_click=open_module,
                    args=(module,),
                )


def render_skills(group, module):

    st.button(
        skill_text("Modules"),
        icon=":material/arrow_back:",
        key="back_modules",
        on_click=back_to_modules,
    )

    st.caption(
        group["id"]
        + " / "
        + skill_text(group["title"])
    )

    st.subheader(label(module))

    skills = group["modules"][module]

    st.caption(
        str(len(skills))
        + " "
        + skill_text("skills")
    )

    for skill in skills:

        skill_id = find_skill_id(
            group["id"],
            module,
            skill
        )

        if not skill_id:
            st.warning(label(skill))
            continue

        with st.container(border=True):

            if st.button(
                label(skill) + "  →",
                key=f"open_skill_{skill_id}",
                width="stretch",
                icon=(
                    ":material/straighten:"
                    if skill_id == "T1.01"
                    else ":material/menu_book:"
                ),
            ):

                st.session_state.selected_skill_id = (
                    skill_id
                )

                st.switch_page("pages/skill.py")

            if skill_id != "T1.01":

                st.caption(
                    skill_text(
                        "Learning materials · Coming soon"
                    )
                )


def render_skills_map(level="SL"):

    st.html(CSS)

    st.session_state.setdefault(
        "skills_category",
        None
    )

    st.session_state.setdefault(
        "skills_module",
        None
    )

    category_id = st.session_state.skills_category

    module = st.session_state.skills_module

    group = next(
        (
            item
            for item in SKILLS_CURRICULUM
            if item["id"] == category_id
        ),
        None
    )

    with st.container(key="skills_directory"):

        render_hero()

        if group is None:

            render_categories()

        elif module not in group["modules"]:

            render_modules(group)

        else:

            render_skills(group, module)

    st.divider()

    st.caption(
        skill_text("ScienceHub learning framework.")
        + " "
        + skill_text(
            "Based on the IB Physics Tools and Inquiry categories."
        )
        + " "
        + skill_text(
            "Individual modules and skills are a proposed ScienceHub curriculum, not an official IB checklist."
        )
    )
