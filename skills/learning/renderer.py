from skills.translations import skill_text
import json
from html import escape
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).parent

BLOCK_STYLES = {
    "definition": (
        "Key definition",
        "#EAF2FC", "#3165A4", "📘"
    ),
    "note": (
        "Remember",
        "#EDF4DA", "#597B21", "💡"
    ),
    "warning": (
        "Common mistake",
        "#FFF3DB", "#B27B20", "⚠"
    ),
    "application": (
        "Real-world application",
        "#E1F4F1", "#21877C", "🌍"
    ),
    "limitation": (
        "Important limitation",
        "#FCE9E9", "#B54848", "!"
    ),
    "question": (
        "Think about it",
        "#F1EAFB", "#8253AC", "?"
    )
}


def colored_block(kind, content):

    title, background, accent, icon = (
        BLOCK_STYLES[kind]
    )

    key = f"learn_block_{kind}"

    st.html(f"""
        <style>
        [class*="st-key-{key}_"] {{
            background: {background};
            border-left: 4px solid {accent};
            border-radius: 12px;
            padding: 18px 22px;
        }}

        [class*="st-key-{key}_"] p,
        [class*="st-key-{key}_"] li {{
            color: #202420;
        }}

        [class*="st-key-{key}_"] .katex {{
            color: #202420;
        }}
        </style>
    """)

    import hashlib

    digest = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()[:16]

    with st.container(
        key=f"{key}_{digest}"
    ):

        st.html(f"""
            <div style="
                color:{accent};
                font-size:14px;
                font-weight:700;
                margin-bottom:8px;
            ">
                {icon} {escape(skill_text(title))}
            </div>
        """)

        st.markdown(content)


def render_learning(skill_id):

    path = ROOT / "content" / f"{skill_id}.json"

    if not path.exists():
        st.info(skill_text("Learning materials · Coming soon"))
        return

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    st.html(f"""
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
                {escape(skill_text("SCIENCEHUB · LEARNING MODULE"))}
            </div>

            <h2 style="color:white;margin:10px 0;">
                {escape(skill_text(data["title"]))}
            </h2>

            <small style="color:#DCE1D5;">
                IB Physics · SL &amp; HL
            </small>
        </div>
    """)

    objectives = "".join(
        f"<div style='margin:7px 0'>"
        f"✓ {escape(skill_text(item))}</div>"
        for item in data.get("objectives", [])
    )

    st.html(f"""
        <div style="
            background:#EDF4DA;
            color:#202420;
            padding:22px;
            border-radius:14px;
            margin:12px 0;
        ">
            <strong style="color:#597B21;">
                {escape(skill_text("Learning objectives"))}
            </strong>

            <p>{escape(skill_text("By the end of this module, you will be able to:"))}</p>

            {objectives}
        </div>
    """)


    if (
        skill_id.startswith("I1.")
        or skill_id == "T3.27"
    ):

        from skills.inquiry.tutor.learning_context import (
            build_learning_context
        )

        from skills.inquiry.tutor.renderer import (
            render_inquiry_tutor
        )

        render_inquiry_tutor(
            skill_id=skill_id,
            context=build_learning_context(data),
            instance_id="learn_" + data.get("version", "1.0"),
            draft=""
        )

    from skills.progress.repository import get_skill_attempts

    from skills.progress.learning_state import (
        completed_questions
    )

    try:

        saved_rows = get_skill_attempts(skill_id)

    except Exception as error:

        st.error(
            skill_text("Your saved learning progress "
            "could not be loaded.")
        )

        print(
            "Progress loading error:",
            type(error).__name__
        )

        return

    questions = [
        block
        for section in data.get("sections", [])
        for block in section.get("blocks", [])
        if block["type"] == "quick_check"
    ]

    completed = completed_questions(
        saved_rows,
        skill_id,
        questions
    )

    total = len(questions)

    if total:

        with st.container(border=True):

            st.markdown("### " + skill_text("Your module progress"))

            count = len(completed)

            c1, c2 = st.columns(2)

            c1.metric(
                skill_text("Completed"),
                f"{count}/{total}"
            )

            c2.metric(
                skill_text("Completion"),
                f"{100 * count / total:.0f}%"
            )

            st.progress(count / total)

            st.caption(
                "Questions completed at least once "
                "in the current content version."
            )

    for index, section in enumerate(
        data.get("sections", []), start=1
    ):

        st.divider()

        st.markdown(
            f"### {index:02d} — {skill_text(section['title'])}"
        )

        for block in section.get("blocks", []):

            kind = block["type"]
            value = block["content"]

            if kind == "text":
                st.markdown(skill_text(value))

            elif kind == "formula":
                from skills.learning.formulas import render_formula

                render_formula(value)

            elif kind == "example":
                with st.container(border=True):
                    st.markdown(
                        "🧮 **" + skill_text("Worked example") + "**"
                    )
                    st.markdown(skill_text(value))

            elif kind in BLOCK_STYLES:

                colored_block(kind, skill_text(value))

                if block.get("answer"):
                    with st.expander(
                        skill_text("Reveal explanation")
                    ):
                        st.markdown(skill_text(block["answer"]))

            elif kind == "quick_check":
                from skills.learning.quick_check import render_quick_check

                render_quick_check(
                    block,
                    skill_id,
                    saved_rows=saved_rows
                )

            elif kind == "linearisation_demo":

                from skills.learning.components.linearisation import (
                    render_linearisation_demo
                )

                render_linearisation_demo(
                    block,
                    skill_id
                )

            elif kind == "linearisation_uncertainty":

                from skills.learning.components.linearisation_uncertainty import (
                    render_linearisation_uncertainty
                )

                render_linearisation_uncertainty(
                    block, skill_id
                )

            elif kind == "linearisation_error_bars":

                from skills.learning.components.linearisation_error_bars import (
                    render_linearisation_error_bars
                )

                render_linearisation_error_bars(
                    block, skill_id
                )

            elif kind == "svg":
                with st.container(border=True):
                    st.image(value.strip(), width="stretch")

                    if block.get("caption"):
                        st.caption(skill_text(block["caption"]))

            elif kind == "image":

                image_path = (
                    ROOT / "assets" / value
                )

                if image_path.is_file():
                    st.image(
                        str(image_path),
                        caption=skill_text(block["caption"]) if block.get("caption") else None,
                        width="stretch"
                    )

    st.divider()
    st.markdown("### " + skill_text("References"))

    for source in data.get("sources", []):

        title = source["title"]
        url = source.get("url")

        if url:
            st.markdown(f"- [{title}]({url})")
        else:
            st.markdown(f"- {title}")

        if source.get("section"):
            st.caption(source["section"])

    if data.get("review_status") == "draft":
        st.caption(
            "Learning material · Draft · "
            "Pending academic review"
        )
