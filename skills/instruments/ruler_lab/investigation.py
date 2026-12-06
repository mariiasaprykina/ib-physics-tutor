from skills.translations import skill_text
import streamlit as st

from skills.instruments.ruler_lab.investigation_repository import (
    create_investigation,
    get_investigations,
    get_investigation,
    save_investigation,
)


VARIABLES = [
    "Object thickness",
    "Parallax length error",
    "True object length",
    "Observer height",
    "Observer position",
    "Object position",
    "Scale division",
]


def render_investigation():

    user_id = st.session_state.get("user_id")

    if not user_id:
        return

    active_key = f"active_investigation_{user_id}"

    st.html(f"""
        <div style="
            background:#202420;
            color:white;
            padding:24px;
            border-radius:16px;
            margin-top:24px;
            margin-bottom:16px;
        ">
            <div style="
                color:#C6F432;
                font-size:12px;
                letter-spacing:2px;
            ">
                {skill_text('SCIENCEHUB · GUIDED INVESTIGATION')}
            </div>
            <h2 style="color:white;margin:10px 0;">
                {skill_text('Investigating parallax error')}
            </h2>
            <p style="color:#DCE1D5;margin:0;">
                {skill_text('Plan, investigate, analyse and evaluate.')}
            </p>
        </div>
    """)

    try:
        investigations = get_investigations()

    except Exception as exc:
        st.error(skill_text("Could not load investigations."))
        print("Investigation error:", exc)
        return

    if st.button(
        skill_text('Start new investigation'),
        key=f"new_investigation_{user_id}",
        type="primary"
    ):

        try:
            row = create_investigation()
            st.session_state[active_key] = row["id"]
            st.rerun()

        except Exception as exc:
            st.error(skill_text("Could not create investigation."))
            print("Investigation error:", exc)

    if not investigations:

        st.info(
            skill_text("Start an investigation to practise "
            "scientific inquiry skills.")
        )

        return

    records = {
        row["id"]: row
        for row in investigations
    }

    options = list(records.keys())

    active_id = st.session_state.get(active_key)

    if active_id not in options:
        active_id = options[0]

    def format_investigation(item_id):

        row = records[item_id]

        date = row["created_at"][:10]

        return (
            f"{date} · "
            f"{skill_text(row['status'].replace('_', ' ').title())} · "
            f"{item_id[:8]}"
        )

    selected_id = st.selectbox(
        skill_text('Open investigation'),
        options=options,
        index=options.index(active_id),
        format_func=format_investigation,
        key=f"investigation_selector_{user_id}_{active_id}"
    )

    st.session_state[active_key] = selected_id

    try:
        row = get_investigation(selected_id)

    except Exception as exc:
        st.error(skill_text("Could not open investigation."))
        print("Investigation error:", exc)
        return

    if not row:
        return

    prefix = f"investigation_{selected_id}"

    readonly = row["status"] == "completed"

    st.markdown(skill_text('### Stage 1 — Research planning'))

    st.markdown(skill_text('**Research question**'))

    st.info(skill_text(row["research_question"]))

    with st.form(f"{prefix}_planning"):

        hypothesis = st.text_area(
            skill_text('Hypothesis'),
            value=row.get("hypothesis") or "",
            placeholder=skill_text('I predict that... because...'),
            height=130,
            disabled=readonly
        )

        choices = ["Not selected"] + VARIABLES

        independent = row.get("independent_variable")

        dependent = row.get("dependent_variable")

        independent = st.selectbox(
            skill_text('Independent variable'),
            choices,
            format_func=skill_text,
            index=(
                choices.index(independent)
                if independent in choices else 0
            ),
            disabled=readonly
        )

        dependent = st.selectbox(
            skill_text('Dependent variable'),
            choices,
            format_func=skill_text,
            index=(
                choices.index(dependent)
                if dependent in choices else 0
            ),
            disabled=readonly
        )

        controls = st.multiselect(
            skill_text('Controlled variables'),
            VARIABLES,
            format_func=skill_text,
            placeholder=skill_text("Choose options"),
            default=[
                value
                for value in (
                    row.get("controlled_variables") or []
                )
                if value in VARIABLES
            ],
            disabled=readonly
        )

        procedure = st.text_area(
            skill_text('Experimental procedure'),
            value=row.get("procedure") or "",
            placeholder=(
                skill_text('Describe how you will collect your experimental data.')
            ),
            height=180,
            disabled=readonly
        )

        submitted = st.form_submit_button(
            skill_text('Save research plan'),
            type="primary",
            disabled=readonly
        )

    if submitted:

        values = {
            "hypothesis": hypothesis.strip(),
            "independent_variable": (
                independent
                if independent != "Not selected"
                else None
            ),
            "dependent_variable": (
                dependent
                if dependent != "Not selected"
                else None
            ),
            "controlled_variables": controls,
            "procedure": procedure.strip(),
        }

        try:

            row = save_investigation(
                selected_id,
                values
            )

            st.success(skill_text("Research plan saved."))

        except Exception as exc:

            st.error(skill_text("Could not save research plan."))
            print("Investigation error:", exc)

    fields = [
        row.get("hypothesis"),
        row.get("independent_variable"),
        row.get("dependent_variable"),
        row.get("controlled_variables"),
        row.get("procedure"),
    ]

    completed = sum(bool(field) for field in fields)

    st.progress(
        completed / len(fields),
        text=skill_text("Research planning: {completed}/5 fields saved", completed=completed)
    )


    from skills.inquiry.assessment.renderer import (
        render_hypothesis_assessment
    )

    render_hypothesis_assessment(row)


    if row["status"] != "completed":

        from skills.inquiry.tutor.renderer import (
            render_inquiry_tutor
        )

        render_inquiry_tutor(
            skill_id="I1.03",
            context={
                "research_question": row["research_question"],
                "experiment": "Virtual ruler laboratory",
                "data_type": "simulated"
            },
            instance_id=row["id"],
            draft=row.get("hypothesis") or ""
        )

    return row
