from skills.translations import skill_text
import random
import streamlit as st


def generate_measurement():

    start = random.randint(0, 30)
    length = random.randint(10, 65)

    return {
        "start": start,
        "length": length,
        "end": start + length,
    }


def ruler_svg(start, length, division=1):

    scale = 8
    origin = 40

    x_start = origin + start * scale
    x_end = origin + (start + length) * scale

    ticks = []

    for mm in range(0, 101, division):

        x = origin + mm * scale

        if mm % 10 == 0:
            height = 48
        elif mm % 5 == 0:
            height = 34
        else:
            height = 22

        ticks.append(
            f'<line x1="{x}" y1="110" '
            f'x2="{x}" y2="{110 + height}" '
            f'stroke="#202420" stroke-width="1.2"/>'
        )

        if mm % 10 == 0:
            ticks.append(
                f'<text x="{x}" y="182" '
                f'text-anchor="middle" '
                f'font-size="17" fill="#202420">'
                f'{mm // 10}</text>'
            )

    return f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 880 240"
         width="100%"
         role="img"
         aria-label="Metric ruler with an object">

        <rect x="{x_start}" y="25"
              width="{length * scale}" height="42"
              rx="4"
              fill="#A4C92A"
              stroke="#587A16"
              stroke-width="2"/>

        <line x1="{x_start}" y1="67"
              x2="{x_start}" y2="110"
              stroke="#687064"
              stroke-dasharray="5 5"/>

        <line x1="{x_end}" y1="67"
              x2="{x_end}" y2="110"
              stroke="#687064"
              stroke-dasharray="5 5"/>

        <rect x="20" y="110"
              width="840" height="100"
              rx="5"
              fill="#F0E4C6"
              stroke="#B6A780"/>

        {''.join(ticks)}

        <text x="440" y="200"
              font-size="13"
              text-anchor="middle"
              fill="#687064">
            cm
        </text>

    </svg>
    """




from skills.instruments.ruler_model import (
    generate_ruler_task,
    get_task_fields
)


LEVEL_NAMES = {
    1: "Basic scale reading",
    2: "Length measurement",
    3: "Measurement uncertainty",
    4: "Advanced measurement"
}


LEVEL_HINTS = {
    1: (
        "Read the positions of both ends. "
        "Remember that 1 cm equals 10 mm."
    ),
    2: (
        "Subtract the initial reading "
        "from the final reading: L = x₂ − x₁."
    ),
    3: (
        "Each rounded reading has a maximum "
        "rounding error of half a scale division. "
        "Add the two bounds for their difference."
    ),
    4: (
        "Determine the scale division first. "
        "Calculate the length and its rounding bound. "
        "Divide the bound by the length "
        "and multiply by 100."
    )
}


def render_ruler():

    import math
    from time import monotonic

    from skills.progress.repository import (
        save_skill_attempt
    )

    user_id = str(
        st.session_state.get("user_id", "")
    )

    key = f"ruler_multilevel_{user_id}"

    if key not in st.session_state:
        st.session_state[key] = generate_ruler_task(1)

    task = st.session_state[key]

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
                SCIENCEHUB · {skill_text("GUIDED PRACTICE")}
            </div>

            <h2 style="color:white;margin:12px 0;">
                {skill_text("Length measurement")}
            </h2>

            <div style="color:#DCE1D5;">
                {skill_text("Virtual laboratory")} · SL & HL
            </div>
        </div>
    """)

    level = st.segmented_control(
        skill_text("Difficulty level"),
        options=[1, 2, 3, 4],
        format_func=lambda n: skill_text("Level {number}", number=n),
        default=task["level"],
        key=f"ruler_level_{user_id}",
        disabled=task["pending"] is not None
    )

    level = level or task["level"]

    if level != task["level"]:

        st.session_state[key] = (
            generate_ruler_task(level)
        )

        st.rerun()

    session_id = task["session_id"]

    st.subheader(skill_text(LEVEL_NAMES[level]))

    if level < 4:

        st.caption(
            skill_text("Scale division: {division} mm", division=task["division"])
        )

    else:

        st.caption(
            skill_text('Determine the scale division yourself.')
        )

    if level >= 3:

        st.info(
            skill_text("Assume that both endpoint readings "
            "are rounded to the nearest scale division. "
            "Calculate the worst-case rounding bound "
            "for their difference.")
        )

    st.image(
        ruler_svg(
            task["start"],
            task["length"],
            task["division"]
        ).strip(),
        width="stretch"
    )

    fields = get_task_fields(task)

    if level == 4:

        st.caption(
            skill_text('Give the percentage rounding bound to two decimal places.')
        )

    if not task["solved"]:

        with st.form(f"ruler_form_{session_id}"):

            answers = {}

            for field, label, expected, competency in fields:

                answers[field] = st.text_input(
                    skill_text(label),
                    placeholder=skill_text('Enter your answer'),
                    key=f"ruler_{session_id}_{field}",
                    disabled=task["pending"] is not None
                )

            submitted = st.form_submit_button(
                skill_text('Check measurements'),
                type="primary",
                width="stretch",
                disabled=task["pending"] is not None
            )

        if submitted:

            parsed = {}

            try:

                for field, value in answers.items():

                    number = float(
                        value.strip().replace(",", ".")
                    )

                    if not math.isfinite(number):
                        raise ValueError()

                    if not 0 <= number <= 100:
                        raise ValueError()

                    parsed[field] = number

            except ValueError:

                st.warning(
                    skill_text("Enter a valid number from "
                    "0 to 100 in every field.")
                )

                return

            task["pending"] = {
                "answers": parsed,
                "attempt": task["attempts"] + 1,
                "hint_used": task["hint_used"],
                "elapsed": int(
                    (monotonic() - task["started_at"])
                    * 1000
                )
            }

        if task["pending"] is not None:

            pending = task["pending"]
            feedback = {}

            try:

                for field, label, expected, competency in fields:

                    answer = pending["answers"][field]

                    tolerance = (
                        0.005001
                        if field == "percentage_bound"
                        else 1e-8
                    )

                    correct = math.isclose(
                        answer,
                        expected,
                        rel_tol=0,
                        abs_tol=tolerance
                    )

                    feedback[field] = {
                        "correct": correct,
                        "answer": answer
                    }

                    save_skill_attempt(
                        skill_id="T1.01",
                        competency_id=competency,
                        activity_type="practice",
                        question_id=(
                            f"LEN-PR-L{level}-{field}"
                        ),
                        attempt_number=pending["attempt"],
                        is_correct=correct,
                        hint_used=pending["hint_used"],
                        selected_answer={
                            "value": answer,
                            "expected": expected,
                            "level": level,
                            "start_mm": task["start"],
                            "end_mm": task["end"],
                            "length_mm": task["length"],
                            "scale_division_mm": task["division"]
                        },
                        response_time_ms=(
                            pending["elapsed"]
                            if field == fields[-1][0]
                            else None
                        ),
                        content_version="2.0",
                        session_id=session_id
                    )

            except Exception as error:

                st.error(
                    skill_text("Results could not be saved. "
                    "Please retry.")
                )

                print(
                    "Practice save error:",
                    type(error).__name__
                )

                if st.button(
                    skill_text('Retry saving'),
                    key=f"retry_{session_id}"
                ):
                    st.rerun()

                return

            task["attempts"] = pending["attempt"]

            task["feedback"] = feedback

            task["solved"] = all(
                item["correct"]
                for item in feedback.values()
            )

            task["pending"] = None

            st.rerun()

        if st.button(
            skill_text('Get a hint'),
            key=f"hint_{session_id}",
            width="stretch"
        ):

            task["hint_used"] = True

        if task["hint_used"]:

            st.info(skill_text(LEVEL_HINTS[level]))

    if task["feedback"]:

        st.markdown(skill_text('#### Measurement results'))

        for field, label, expected, competency in fields:

            result = task["feedback"][field]

            if result["correct"]:

                st.success(
                    f"{skill_text(label)}: {result['answer']:g} — {skill_text('Correct')}"
                )

            else:

                st.error(
                    f"{skill_text(label)}: {result['answer']:g} — {skill_text('Try again')}"
                )

    if task["solved"]:

        st.success(skill_text("Measurement completed!"))

        st.markdown(skill_text('#### Solution'))

        if level == 4:

            st.latex(
                f"d = {task['division']}"
            )

        st.latex(
            f"x_1 = {task['start']}"
        )

        st.latex(
            f"x_2 = {task['end']}"
        )

        if level >= 2:

            st.latex(
                f"L = {task['end']} - "
                f"{task['start']} = "
                f"{task['length']}"
            )

        if level >= 3:

            st.latex(
                r"\Delta x = \frac{d}{2} = "
                + f"{task['reading_bound']:g}"
            )

            st.latex(
                r"\Delta L = 2\Delta x = "
                + f"{task['length_bound']:g}"
            )

        if level == 4:

            st.latex(
                r"\varepsilon = "
                r"\frac{\Delta L}{L}\cdot100"
                + r"\% = "
                + f"{task['percentage_bound']:.2f}"
                + r"\%"
            )

        st.caption(
            skill_text('All lengths and absolute rounding bounds are expressed in millimetres.')
        )

    st.caption(
        skill_text(
            "Attempts: {attempts} · Hint used: {hint}",
            attempts=task["attempts"],
            hint=skill_text("Yes" if task["hint_used"] else "No")
        )
    )

    if st.button(
        skill_text('New measurement'),
        icon=":material/refresh:",
        key=f"new_{session_id}",
        width="stretch"
    ):

        st.session_state[key] = (
            generate_ruler_task(level)
        )

        st.rerun()

    st.caption(
        skill_text('Simulated measurement · Not real experimental data.')
    )
