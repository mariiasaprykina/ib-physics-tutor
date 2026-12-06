from skills.translations import skill_text
import json
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from skills.curriculum import SKILLS_CURRICULUM
from skills.registry import find_skill_id

from skills.progress.repository import get_skill_attempts

from skills.progress.analytics import (
    calculate_metrics,
    competency_profile,
    daily_activity
)


ROOT = Path(__file__).resolve().parents[1]

COLORS = {
    "lime": "#EDF4DA",
    "blue": "#EAF2FC",
    "purple": "#F1EAFB",
    "orange": "#FFF3DB",
    "grey": "#F0F1EE"
}


def format_metric(value, suffix=""):

    if value is None:
        return "—"

    return f"{value:g}{suffix}"


def load_questions(skill_id):

    path = (
        ROOT / "learning" / "content"
        / f"{skill_id}.json"
    )

    if not path.exists():
        return []

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    return [
        block
        for section in data["sections"]
        for block in section["blocks"]
        if block["type"] == "quick_check"
    ]


def metric_card(title, value, description,
                icon, background, accent):

    st.html(f"""
        <div style="
            background:{background};
            color:#202420;
            padding:22px;
            border-radius:16px;
            min-height:160px;
            margin-bottom:8px;
        ">
            <div style="
                font-size:24px;
                color:{accent};
            ">{icon}</div>

            <div style="
                font-size:13px;
                margin-top:12px;
            ">{escape(title)}</div>

            <div style="
                font-size:36px;
                font-weight:750;
                margin:6px 0;
            ">{escape(str(value))}</div>

            <div style="
                font-size:12px;
                color:#687064;
            ">{escape(description)}</div>
        </div>
    """)


def render_hero(explored, total, completed,
                question_total):

    ratio = (
        completed / question_total
        if question_total else 0
    )

    arc = 245.04 * min(ratio, 1)

    st.html(f"""
        <div style="
            background:#202420;
            color:white;
            border-radius:22px;
            padding:32px;
            display:flex;
            align-items:center;
            justify-content:space-between;
            flex-wrap:wrap;
            gap:24px;
            margin-bottom:20px;
        ">
            <div>
                <div style="
                    color:#C6F432;
                    font-size:11px;
                    font-weight:700;
                    letter-spacing:2px;
                ">
                    {escape(skill_text('SCIENCEHUB / STUDENT DASHBOARD'))}
                </div>

                <h1 style="
                    color:white;
                    margin:12px 0;
                    font-size:36px;
                ">
                    {escape(skill_text('Your learning journey'))}
                </h1>

                <p style="color:#DCE1D5;">
                    Small steps. Stronger understanding.
                    Better results.
                </p>

                <div style="
                    color:#DCE1D5;
                    font-size:12px;
                    margin-top:24px;
                ">
                    {escape(skill_text('SKILLS EXPLORED'))}
                </div>

                <div style="
                    color:#C6F432;
                    font-size:32px;
                    font-weight:700;
                ">
                    {explored} / {total}
                </div>
            </div>

            <svg xmlns="http://www.w3.org/2000/svg"
                 width="145" height="145"
                 viewBox="0 0 100 100">

                <circle cx="50" cy="50" r="39"
                        fill="none"
                        stroke="#42483D"
                        stroke-width="8"/>

                <circle cx="50" cy="50" r="39"
                        fill="none"
                        stroke="#C6F432"
                        stroke-width="8"
                        stroke-dasharray="{arc} 245.04"
                        stroke-linecap="round"
                        transform="rotate(-90 50 50)"/>

                <text x="50" y="49"
                      text-anchor="middle"
                      font-size="21"
                      font-weight="700"
                      fill="white">
                    {completed}/{question_total}
                </text>

                <text x="50" y="64"
                      text-anchor="middle"
                      font-size="9"
                      fill="#DCE1D5">
                    Quick checks
                </text>

            </svg>
        </div>
    """)


def render_skills_map(all_rows):

    st.markdown(skill_text('### Physics Skills Map'))

    explored = {
        row["skill_id"]
        for row in all_rows
    }

    for category in SKILLS_CURRICULUM:

        category_id = category["id"]

        total = sum(
            len(items)
            for items in category["modules"].values()
        )

        count = sum(
            1 for skill_id in explored
            if skill_id.startswith(category_id + ".")
        )

        ratio = min(count / total, 1) if total else 0

        st.html(f"""
            <div style="
                border:1px solid #DCE1D5;
                border-radius:14px;
                background:white;
                color:#202420;
                padding:18px;
                margin:8px 0;
            ">
                <div style="
                    display:flex;
                    align-items:center;
                    gap:14px;
                ">
                    <div style="
                        background:#EDF4DA;
                        color:#597B21;
                        padding:12px;
                        border-radius:10px;
                        font-weight:700;
                    ">
                        {escape(category_id)}
                    </div>

                    <div style="flex:1;">
                        <strong>
                            {escape(skill_text(category["title"]))}
                        </strong>

                        <div style="
                            font-size:12px;
                            color:#687064;
                        ">
                            {escape(skill_text("{count} of {total} skills attempted", count=count, total=total))}
                        </div>
                    </div>

                    <strong>
                        {count}/{total}
                    </strong>
                </div>

                <div style="
                    background:#E7EAE2;
                    height:7px;
                    border-radius:20px;
                    margin-top:16px;
                ">
                    <div style="
                        background:#A4C92A;
                        width:{ratio*100}%;
                        height:7px;
                        border-radius:20px;
                    "></div>
                </div>
            </div>
        """)


def render_competencies(profile):

    styles = {
        "Independent": (
            "#EDF4DA", "#597B21", "✓",
            "First attempt"
        ),
        "Solved after retry": (
            "#EAF2FC", "#3165A4", "↻",
            "After retry"
        ),
        "With assistance": (
            "#FFF3DB", "#A27627", "?",
            "With hints"
        ),
        "In progress": (
            "#F1EAFB", "#8253AC", "…",
            "In progress"
        ),
        "Not attempted": (
            "#F0F1EE", "#687064", "○",
            "Not attempted"
        )
    }

    for item in profile:

        background, accent, icon, label = (
            styles[item["status"]]
        )

        st.html(f"""
            <div style="
                background:{background};
                color:#202420;
                border-radius:10px;
                padding:14px 16px;
                margin:6px 0;
                display:flex;
                align-items:center;
                flex-wrap:wrap;
                gap:12px;
            ">
                <div style="
                    color:{accent};
                    font-size:22px;
                    font-weight:700;
                ">{icon}</div>

                <div style="flex:1;">
                    <strong>
                        {escape(skill_text(item["competency"]))}
                    </strong>

                    <div style="
                        font-size:12px;
                        color:#687064;
                    ">
                        {escape(skill_text("Attempts: {count}", count=item["attempts"]))}
                    </div>
                </div>

                <div style="
                    color:{accent};
                    font-size:12px;
                    font-weight:700;
                ">
                    {escape(skill_text(label))}
                </div>
            </div>
        """)


def render_progress():

    skill_id = "T1.01"

    questions = load_questions(skill_id)

    try:
        all_rows = get_skill_attempts()
    except Exception:
        st.error(skill_text("Progress could not be loaded."))
        return

    versions = {
        q["id"]: q.get("content_version", "1.0")
        for q in questions
    }

    rows = [
        row for row in all_rows
        if row["skill_id"] == skill_id
        and row["activity_type"] == "learn"
        and row["question_id"] in versions
        and row.get("content_version", "1.0")
        == versions[row["question_id"]]
    ]

    metrics = calculate_metrics(rows)

    completed = metrics["unique_solved"]
    total = len(questions)

    total_skills = sum(
        len(items)
        for category in SKILLS_CURRICULUM
        for items in category["modules"].values()
    )

    explored = len({
        row["skill_id"]
        for row in all_rows
    })

    render_hero(
        explored, total_skills,
        completed, total
    )

    st.caption(
        skill_text('Quick-check statistics · Length')
    )

    c1, c2 = st.columns(2)

    with c1:

        metric_card(
            skill_text('First-attempt accuracy'),
            format_metric(
                metrics["first_attempt_accuracy"], "%"
            ),
            skill_text('Correct first submissions'),
            "◎",
            COLORS["lime"],
            "#597B21"
        )

        metric_card(
            skill_text('Solved without hints'),
            format_metric(
                metrics["without_hints"], "%"
            ),
            skill_text('Among solved question sessions'),
            "◇",
            COLORS["purple"],
            "#8253AC"
        )

    with c2:

        metric_card(
            skill_text('Questions completed'),
            completed,
            f"Out of {total} available",
            "✓",
            COLORS["blue"],
            "#3165A4"
        )

        metric_card(
            skill_text('Average attempts'),
            format_metric(
                metrics["average_attempts_to_solve"]
            ),
            skill_text('Per solved question session'),
            "↻",
            COLORS["orange"],
            "#A27627"
        )

    st.divider()

    st.markdown(skill_text('### Learning activity'))

    activity = daily_activity(rows)

    if activity:

        df = pd.DataFrame(activity)

        st.bar_chart(
            df.set_index("date")[
                ["correct", "incorrect"]
            ],
            color=["#A4C92A", "#CE7777"],
            stack=False
        )

        st.caption(skill_text('Length quick checks · UTC dates'))

    else:

        st.info(
            skill_text("Complete a quick check to start "
            "building your learning history.")
        )

    st.divider()

    render_skills_map(all_rows)

    st.divider()

    st.markdown(skill_text('### Current learning module'))

    with st.container(border=True):

        st.caption(skill_text('T1.01 · MEASUREMENT'))

        st.subheader(skill_text('Length'))

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(skill_text('Learn'), f"{completed}/{total}")
        c2.metric(skill_text('Explore'), "—")
        from skills.progress.practice_analytics import (
            practice_history,
            practice_metrics
        )

        practical = practice_metrics(
            practice_history(all_rows, skill_id)
        )

        c3.metric(
            skill_text('Practice'),
            practical["completed"]
        )
        c4.metric(skill_text('Assessment'), "—")

        st.caption(
            skill_text('Practice shows completed measurements. Assessment history is displayed below. Explore tracking is not connected yet.')
        )

        st.divider()

        st.markdown(skill_text('#### Competency profile'))

        profile = competency_profile(
            rows, questions
        )

        render_competencies(profile)

        st.caption(
            skill_text('Statuses describe recorded quick-check performance, not mastery of a competency.')
        )

    st.divider()

    from skills.progress.practice_dashboard import (
        render_practice_dashboard
    )

    render_practice_dashboard(
        skill_id, all_rows
    )

    st.divider()

    from skills.progress.assessment_dashboard import (
        render_assessment_dashboard
    )

    render_assessment_dashboard(
        skill_id,
        all_rows
    )

    st.divider()

    st.markdown(skill_text('### Your next steps'))

    with st.container(border=True):

        review = [
            item["competency"]
            for item in profile
            if item["status"] in (
                "With assistance",
                "In progress",
                "Solved after retry"
            )
        ]

        unattempted = [
            item["competency"]
            for item in profile
            if item["status"] == "Not attempted"
        ]

        if review:

            st.markdown(skill_text('**Review these topics**'))

            for competency in review:
                st.markdown(f"- {skill_text(competency)}")

        if unattempted:

            st.markdown(skill_text('**Continue learning**'))

            for competency in unattempted:
                st.markdown(f"- {skill_text(competency)}")

        if not review and not unattempted and total:

            st.success(
                skill_text("All quick checks have a recorded "
                "successful first attempt without hints. "
                "Continue with Assessment.")
            )

        if st.button(
            skill_text('Continue learning Length →'),
            type="primary",
            width="stretch"
        ):

            st.session_state["selected_skill_id"] = (
                skill_id
            )

            st.switch_page("pages/skill.py")

    st.caption(
        skill_text('ScienceHub · Formative learning analytics')
    )
