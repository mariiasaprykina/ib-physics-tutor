from skills.inquiry.tutor.support_state import (
    register_learning_event
)

from skills.inquiry.tutor.support_service import (
    prepare_adaptive_support
)


def record_quick_check_result(
    skill_id,
    question_id,
    session_id,
    attempt_number,
    is_correct,
    hint_used=False
):

    if not (
        skill_id.startswith("I1.")
        or skill_id == "T3.27"
    ):
        return None

    if is_correct and hint_used:
        event = "neutral"

    elif is_correct:
        event = "success"

    else:
        event = "difficulty"

    event_id = (
        f"quick_check:{session_id}:"
        f"{question_id}:{attempt_number}"
    )

    initial = prepare_adaptive_support(skill_id)

    return register_learning_event(
        skill_id=skill_id,
        event=event,
        event_id=event_id,
        initial_level=initial["support_level"]
    )
