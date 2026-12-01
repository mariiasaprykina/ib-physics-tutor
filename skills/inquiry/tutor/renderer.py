
from skills.inquiry.tutor.support_state import (
    get_support_state
)

from skills.inquiry.tutor.adaptive import (
    get_support_instruction,
    SupportProfile
)

from skills.inquiry.tutor.support_indicator import (
    render_support_indicator
)

from skills.inquiry.tutor.support_service import prepare_adaptive_support

from uuid import uuid4
from time import monotonic

from skills.inquiry.tutor.repository import save_tutor_event
from skills.inquiry.tutor.engine import MODEL
from skills.inquiry.tutor.prompts import TUTOR_VERSION

import streamlit as st

from skills.translations import skill_text

from skills.inquiry.tutor.engine import (
    get_tutor_response
)

from skills.inquiry.tutor.actions import (
    HELP_ACTIONS
)


def render_inquiry_tutor(
    skill_id,
    context,
    instance_id,
    draft=""
):

    user_id = st.session_state.get("user_id")

    if not user_id:
        return

    prefix = (
        f"inquiry_tutor_{user_id}_"
        f"{skill_id}_{instance_id}"
    )

    history_key = f"{prefix}_history"
    events_key = f"{prefix}_events"

    if history_key not in st.session_state:
        st.session_state[history_key] = []

    if events_key not in st.session_state:
        st.session_state[events_key] = []


    session_key = f"{prefix}_analytics_session"

    if session_key not in st.session_state:
        st.session_state[session_key] = str(uuid4())

    analytics_session = st.session_state[session_key]

    history = st.session_state[history_key]
    events = st.session_state[events_key]

    with st.expander(
        skill_text("AI Research Assistant"),
        expanded=bool(history)
    ):

        st.caption(
            skill_text(
                "Get guidance without receiving "
                "the final answer."
            )
        )

        st.markdown(
            "#### " + skill_text("How can I help you?")
        )

        selected_prompt = None
        selected_label = None
        assistance_type = "custom"

        for action_id, action in HELP_ACTIONS.items():

            if st.button(
                skill_text(action["label"]),
                key=f"{prefix}_{action_id}",
                use_container_width=True,
                disabled=(
                    len(history) >= 40
                    or (
                        action_id == "improve"
                        and not draft.strip()
                    )
                )
            ):

                selected_prompt = action["prompt"]
                selected_label = skill_text(
                    action["label"]
                )
                assistance_type = action_id

        st.divider()

        for message in history:

            with st.chat_message(message["role"]):

                st.markdown(
                    message.get(
                        "display_content",
                        message["content"]
                    )
                )

        with st.form(
            f"{prefix}_form",
            clear_on_submit=True
        ):

            question = st.text_area(
                skill_text("Ask AI tutor"),
                placeholder=skill_text(
                    "I don't know how to start..."
                ),
                max_chars=1500,
                height=100
            )

            submitted = st.form_submit_button(
                skill_text("Send"),
                type="primary",
                disabled=len(history) >= 40
            )

        if submitted and question.strip():

            selected_prompt = question.strip()
            selected_label = question.strip()
            assistance_type = "custom"

        if selected_prompt and len(history) < 40:

            student_message = {
                "role": "user",
                "content": selected_prompt
            }

            try:

                with st.spinner(
                    skill_text("Thinking...")
                ):

                    started_at = monotonic()

                    support = prepare_adaptive_support(
                        skill_id=skill_id,
                        requested_action=assistance_type
                    )


                    dynamic_state = get_support_state(
                        skill_id,
                        initial_level=support["support_level"]
                    )

                    effective_level = max(
                        dynamic_state.level,
                        3 if assistance_type == "structure"
                        else 2 if assistance_type in (
                            "concept", "example"
                        )
                        else 1
                    )

                    support["support_level"] = effective_level

                    support["support_reason"] = (
                        dynamic_state.reason
                        if effective_level == dynamic_state.level
                        else "explicit_support_requested"
                    )

                    support["instruction"] = (
                        get_support_instruction(
                            SupportProfile(
                                level=effective_level,
                                reason=support["support_reason"]
                            )
                        )
                    )

                    adaptive_context = {
                        **context,
                        "_adaptive_instruction":
                            support["instruction"]
                    }

                    answer = get_tutor_response(
                        skill_id=skill_id,
                        context=adaptive_context,
                        messages=[
                            {
                                "role": m["role"],
                                "content": m["content"]
                            }
                            for m in history
                        ] + [student_message],
                        draft=draft
                    )

                student_message["display_content"] = (
                    selected_label
                )

                history.append(student_message)

                history.append({
                    "role": "assistant",
                    "content": answer
                })


                event = {
                    "session_id": analytics_session,
                    "skill_id": skill_id,
                    "instance_id": str(instance_id),
                    "learning_mode": (
                        "learn"
                        if context.get("mode") == "learn"
                        else "practice"
                    ),
                    "assistance_type": assistance_type,
                    "draft_present": bool(draft.strip()),
                    "request_number": len(events) + 1,
                    "response_time_ms": int(
                        (monotonic() - started_at) * 1000
                    ),
                    "ui_language": st.session_state.get(
                        "ui_language", "en"
                    ),
                    "ai_language": st.session_state.get(
                        "ai_language", "auto"
                    ),
                    "model": MODEL,
                    "tutor_version": TUTOR_VERSION
                }


                event.update({
                    "support_level": support["support_level"],
                    "support_reason": support["support_reason"],
                    "adaptive_version": support["adaptive_version"]
                })

                events.append(event)

                try:
                    save_tutor_event(event)

                except Exception as error:

                    st.session_state[
                        f"{prefix}_analytics_error"
                    ] = True

                    print(
                        "Tutor analytics save error:",
                        type(error).__name__
                    )

                st.rerun()

            except Exception as exc:

                st.error(
                    skill_text(
                        "AI tutor is temporarily unavailable."
                    )
                )

                print(
                    "Inquiry tutor:",
                    type(exc).__name__
                )


        if st.session_state.get(
            f"{prefix}_analytics_error"
        ):
            st.caption(
                skill_text(
                    "Some assistance statistics could not be saved."
                )
            )


        if events:
            last_level = events[-1].get("support_level")

            if last_level is not None:
                st.caption(
                    skill_text("Last AI assistance")
                )
                render_support_indicator(last_level)

        help_count = sum(
            message["role"] == "assistant"
            for message in history
        )

        st.caption(
            f"{skill_text('AI assistance requests')}: "
            f"{help_count}"
        )

        if len(history) >= 40:

            st.warning(
                skill_text(
                    "Session assistance limit reached."
                )
            )
