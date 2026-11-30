import streamlit as st
from html import escape
from skills.curriculum import SKILLS_CURRICULUM


CSS = """
<style>
.sh-skills {
    color: #202420;
    font-family: inherit;
}

.sh-skills-hero {
    background: #202420;
    color: #FFFFFF;
    padding: 28px;
    border-radius: 20px;
    margin: 12px 0 24px;
}

.sh-skills-hero h2 {
    color: #FFFFFF !important;
    font-size: 2rem;
    margin: 8px 0;
}

.sh-skills-eyebrow {
    color: #C6F432;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.sh-skills-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-top: 24px;
}

.sh-skills-metric {
    border-top: 1px solid #495146;
    padding-top: 12px;
}

.sh-skills-metric strong {
    color: #C6F432;
    font-size: 30px;
    display: block;
}

.sh-skills-metric span {
    color: #DCE1D5;
    font-size: 13px;
}

.sh-skills-section {
    font-size: 12px;
    font-weight: 700;
    color: #687064;
    letter-spacing: 2px;
    margin: 26px 0 12px;
}

.sh-skills-category {
    background: #FFFFFF;
    border: 1px solid #DCE1D5;
    border-radius: 16px;
    margin-bottom: 12px;
    overflow: hidden;
}

.sh-skills summary {
    cursor: pointer;
    list-style: none;
    user-select: none;
}

.sh-skills summary::-webkit-details-marker {
    display: none;
}

.sh-skills-category > summary {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
}

.sh-skills-number {
    background: #E9F3D5;
    color: #202420;
    border-radius: 12px;
    min-width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    font-weight: 700;
}

.sh-skills-title {
    flex: 1;
    min-width: 0;
}

.sh-skills-title small {
    color: #687064;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.sh-skills-title strong {
    display: block;
    font-size: 17px;
    margin: 4px 0;
}

.sh-skills-count {
    color: #687064;
    font-size: 12px;
}

.sh-skills-category > summary::after,
.sh-skills-module > summary::after {
    content: "+";
    color: #687064;
    font-size: 22px;
    margin-left: auto;
}

.sh-skills-category[open] > summary::after,
.sh-skills-module[open] > summary::after {
    content: "−";
}

.sh-skills-category[open] > summary {
    background: #F6F8F0;
    border-bottom: 1px solid #DCE1D5;
}

.sh-skills-content {
    padding: 12px;
}

.sh-skills-module {
    background: #F6F7F2;
    border-radius: 10px;
    margin: 8px 0;
}

.sh-skills-module > summary {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px;
    font-weight: 600;
    font-size: 14px;
}

.sh-skills-module-number {
    color: #687064;
    font-size: 12px;
}

.sh-skills-list {
    padding: 0 16px 16px;
}

.sh-skills-item {
    padding: 10px 0;
    border-top: 1px solid #DCE1D5;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.sh-skills-dot {
    border: 1px solid #84936C;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    flex-shrink: 0;
}

.sh-skills-soon {
    color: #687064;
    font-size: 11px;
    padding-top: 12px;
    letter-spacing: 0.5px;
}

.sh-skills summary:hover {
    background: #E9F3D5;
}

.sh-skills summary:focus-visible {
    outline: 2px solid #84936C;
    outline-offset: -3px;
}

.sh-skills-footer {
    color: #687064;
    font-size: 12px;
    line-height: 1.6;
    margin: 20px 0;
}

@media(max-width: 600px) {
    .sh-skills-hero {
        padding: 20px;
    }

    .sh-skills-category > summary {
        padding: 14px;
        gap: 10px;
    }

    .sh-skills-title strong {
        font-size: 15px;
    }

    .sh-skills-number {
        min-width: 38px;
        height: 38px;
    }
}
</style>
"""



from skills.translations import skill_text, show_english_terms


def tr(text):
    return escape(skill_text(text))


def bilingual(text):
    translated = skill_text(text)

    result = escape(translated)

    if show_english_terms() and translated != text:
        result += (
            '<div class="sh-english-term" dir="ltr">'
            + escape(text)
            + '</div>'
        )

    return result


def render_skills_map(level="SL"):

    lang = st.session_state.get("ui_language", "en")
    direction = "rtl" if lang == "ar" else "ltr"

    categories = len(SKILLS_CURRICULUM)

    module_count = sum(
        len(group["modules"])
        for group in SKILLS_CURRICULUM
    )

    skill_count = sum(
        len(skills)
        for group in SKILLS_CURRICULUM
        for skills in group["modules"].values()
    )

    extra_css = """
    <style>
    .sh-english-term {
        font-size: 11px;
        font-weight: 400;
        color: #687064;
        margin-top: 4px;
        line-height: 1.4;
    }

    .sh-skills-item > div {
        flex: 1;
    }

    .sh-skills[dir="rtl"] .sh-skills-category > summary::after,
    .sh-skills[dir="rtl"] .sh-skills-module > summary::after {
        margin-left: 0;
        margin-right: auto;
    }
    </style>
    """

    parts = [
        CSS,
        extra_css,
        f'<div class="sh-skills" dir="{direction}">',
        f"""
        <div class="sh-skills-hero">
            <div class="sh-skills-eyebrow">
                SCIENCEHUB / PHYSICS SKILLS
            </div>

            <h2>{tr("Physics Skills Map")}</h2>

            <p>
                {tr("Explore the practical, mathematical and scientific skills used in IB Physics.")}
            </p>

            <small>IB Physics · SL &amp; HL</small>

            <div class="sh-skills-metrics">
                <div class="sh-skills-metric">
                    <strong>{categories}</strong>
                    <span>{tr("Categories")}</span>
                </div>

                <div class="sh-skills-metric">
                    <strong>{module_count}</strong>
                    <span>{tr("Modules")}</span>
                </div>

                <div class="sh-skills-metric">
                    <strong>{skill_count}</strong>
                    <span>{tr("Skills")}</span>
                </div>
            </div>
        </div>
        """
    ]

    for index, group in enumerate(SKILLS_CURRICULUM):

        if index == 0:
            parts.append(
                '<div class="sh-skills-section">'
                f'01 / {tr("TOOLS")}</div>'
            )

        if index == 3:
            parts.append(
                '<div class="sh-skills-section">'
                f'02 / {tr("INQUIRY PROCESS")}</div>'
            )

        total = sum(
            len(items)
            for items in group["modules"].values()
        )

        parts.append(f"""
        <details class="sh-skills-category">
            <summary>
                <div class="sh-skills-number">
                    {escape(group["id"])}
                </div>

                <div class="sh-skills-title">
                    <small>{tr(group["label"])}</small>
                    <strong>
                        {bilingual(group["title"])}
                    </strong>
                    <div class="sh-skills-count">
                        {len(group["modules"])} {tr("modules")}
                        · {total} {tr("skills")}
                    </div>
                </div>
            </summary>

            <div class="sh-skills-content">
        """)

        for number, (module, skills) in enumerate(
            group["modules"].items(), start=1
        ):

            parts.append(f"""
            <details class="sh-skills-module">
                <summary>
                    <span class="sh-skills-module-number">
                        {number:02d}
                    </span>
                    <div style="flex:1">
                        {bilingual(module)}
                    </div>
                </summary>

                <div class="sh-skills-list">
            """)

            for skill in skills:
                parts.append(f"""
                <div class="sh-skills-item">
                    <span class="sh-skills-dot"></span>
                    <div>{bilingual(skill)}</div>
                </div>
                """)

            parts.append(f"""
                <div class="sh-skills-soon">
                    {tr("Learning materials · Coming soon")}
                </div>
                </div>
            </details>
            """)

        parts.append("</div></details>")

    parts.append(f"""
        <div class="sh-skills-footer">
            {tr("ScienceHub learning framework.")}
            {tr("Based on the IB Physics Tools and Inquiry categories.")}
            {tr("Individual modules and skills are a proposed ScienceHub curriculum, not an official IB checklist.")}
            {tr("Learning materials are under development.")}
        </div>
        </div>
    """)

    st.html("".join(parts))
