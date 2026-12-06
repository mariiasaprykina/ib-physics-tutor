from html import escape
from skills.translations import skill_text
import pandas as pd
import streamlit as st

from skills.progress.practice_analytics import (
    practice_history,
    practice_metrics,
    field_performance
)


LEVEL_NAMES = {
    1: "Basic scale reading",
    2: "Length measurement",
    3: "Measurement uncertainty",
    4: "Advanced measurement"
}


def display_value(value, suffix=""):

    if value is None:
        return "—"

    return f"{value:g}{suffix}"


def render_practice_dashboard(skill_id, all_rows):

    history = practice_history(
        all_rows, skill_id
    )

    st.html(f"""
        <div style="
            background:#202420;
            color:white;
            border-radius:18px;
            padding:26px;
            margin-bottom:16px;
        ">
            <div style="
                color:#C6F432;
                font-size:11px;
                letter-spacing:2px;
                font-weight:700;
            ">
                {escape(skill_text('SCIENCEHUB · PRACTICE ANALYTICS'))}
            </div>

            <h2 style="color:white;margin:12px 0;">
                {escape(skill_text('Practical performance'))}
            </h2>

            <div style="color:#DCE1D5;">
                {escape(skill_text('Length measurement · Levels 1–4'))}
            </div>
        </div>
    """)

    if not history:

        st.info(
            skill_text("Complete a practice measurement "
            "to start building your practical "
            "skills profile.")
        )

        return

    metrics = practice_metrics(history)

    c1, c2 = st.columns(2)

    c1.metric(
        skill_text('Completed measurements'),
        metrics["completed"]
    )

    c2.metric(
        skill_text('First-attempt accuracy'),
        display_value(
            metrics["first_accuracy"], "%"
        )
    )

    c1.metric(
        skill_text('Solved without hints'),
        display_value(
            metrics["without_hints"], "%"
        )
    )

    c2.metric(
        skill_text('Average attempts'),
        display_value(
            metrics["average_attempts"]
        )
    )

    c1.metric(
        skill_text('Median time to solve'),
        display_value(
            metrics["median_time"], " s"
        )
    )

    c2.metric(
        skill_text('Completion rate'),
        display_value(
            metrics["completion_rate"], "%"
        )
    )

    st.caption(
        skill_text('One measurement is counted as one task. Time includes pauses and repeated attempts.')
    )

    st.divider()

    st.markdown(skill_text('### Performance by level'))

    table = []

    for level, name in LEVEL_NAMES.items():

        subset = [
            item for item in history
            if item["level"] == level
        ]

        result = practice_metrics(subset)

        accuracy = result["first_accuracy"]

        st.markdown(
            f"**{skill_text('Level {level}', level=level)} · {skill_text(name)}**"
        )

        if accuracy is not None:

            st.progress(
                accuracy / 100,
                text=(
                    skill_text("First-attempt accuracy: {accuracy}%", accuracy=f"{accuracy:g}")
                )
            )

        else:

            st.caption(skill_text('Not yet assessed'))

        st.caption(
            skill_text("{completed} completed out of {attempted} recorded measurements", completed=result["completed"], attempted=result["attempted"])
        )

        table.append({
            "Level": level,
            "Attempted": result["attempted"],
            "Completed": result["completed"],
            "First attempt": display_value(
                accuracy, "%"
            ),
            "Without hints": display_value(
                result["without_hints"], "%"
            )
        })

    with st.expander(skill_text('Detailed level statistics')):

        st.dataframe(
            pd.DataFrame(table).rename(columns=skill_text),
            hide_index=True,
            width="stretch"
        )

    st.divider()

    st.markdown(skill_text('### Individual practical skills'))

    profile = field_performance(history)

    for item in profile:

        st.markdown(f"**{skill_text(item['label'])}**")

        accuracy = item["accuracy"]

        if accuracy is None:

            st.caption(skill_text('Not yet assessed'))

            continue

        st.progress(
            accuracy / 100,
            text=f"{accuracy:g}%"
        )

        st.caption(
            f"{item['correct']} correct out of "
            f"{item['total']} first submissions"
        )

    st.divider()

    st.markdown(skill_text('### Recommended revision'))

    review = [
        item for item in profile
        if item["total"] >= 3
        and item["accuracy"] < 70
    ]

    if review:

        for item in sorted(
            review,
            key=lambda item: item["accuracy"]
        ):

            st.warning(
                f"Review {item['label'].lower()} "
                f"({item['accuracy']:g}%)."
            )

    else:

        st.info(
            skill_text("Continue practising to build "
            "a more detailed skills profile.")
        )

    st.caption(
        skill_text('Recommendations require at least three first submissions per skill. Recorded accuracy is not proof of mastery.')
    )
