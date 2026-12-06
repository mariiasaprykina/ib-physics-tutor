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

    st.html("""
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
                SCIENCEHUB · PRACTICE ANALYTICS
            </div>

            <h2 style="color:white;margin:12px 0;">
                Practical performance
            </h2>

            <div style="color:#DCE1D5;">
                Length measurement · Levels 1–4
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
        "Completed measurements",
        metrics["completed"]
    )

    c2.metric(
        "First-attempt accuracy",
        display_value(
            metrics["first_accuracy"], "%"
        )
    )

    c1.metric(
        "Solved without hints",
        display_value(
            metrics["without_hints"], "%"
        )
    )

    c2.metric(
        "Average attempts",
        display_value(
            metrics["average_attempts"]
        )
    )

    c1.metric(
        "Median time to solve",
        display_value(
            metrics["median_time"], " s"
        )
    )

    c2.metric(
        "Completion rate",
        display_value(
            metrics["completion_rate"], "%"
        )
    )

    st.caption(
        "One measurement is counted as one task. "
        "Time includes pauses and repeated attempts."
    )

    st.divider()

    st.markdown("### Performance by level")

    table = []

    for level, name in LEVEL_NAMES.items():

        subset = [
            item for item in history
            if item["level"] == level
        ]

        result = practice_metrics(subset)

        accuracy = result["first_accuracy"]

        st.markdown(
            f"**Level {level} · {name}**"
        )

        if accuracy is not None:

            st.progress(
                accuracy / 100,
                text=(
                    f"First-attempt accuracy: "
                    f"{accuracy:g}%"
                )
            )

        else:

            st.caption("Not yet assessed")

        st.caption(
            f"{result['completed']} completed "
            f"out of {result['attempted']} "
            "recorded measurements"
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

    with st.expander("Detailed level statistics"):

        st.dataframe(
            pd.DataFrame(table),
            hide_index=True,
            width="stretch"
        )

    st.divider()

    st.markdown("### Individual practical skills")

    profile = field_performance(history)

    for item in profile:

        st.markdown(f"**{item['label']}**")

        accuracy = item["accuracy"]

        if accuracy is None:

            st.caption("Not yet assessed")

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

    st.markdown("### Recommended revision")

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
        "Recommendations require at least three "
        "first submissions per skill. "
        "Recorded accuracy is not proof of mastery."
    )
