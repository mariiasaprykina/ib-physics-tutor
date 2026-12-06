from time import monotonic

from skills.mathematics.assessment.persistence import (
    start_linearisation_session,
    save_linearisation_result
)


def initialise_assessment_session(state, task, level):

    if "started_at" not in state:
        state["started_at"] = monotonic()

    if not state.get("database_session_id"):

        state["database_session_id"] = (
            start_linearisation_session(task, level)
        )

    state.setdefault("result_saved", False)
    state.setdefault("save_error", None)

    return state["database_session_id"]


def finalise_assessment_session(state, task, result):

    if state.get("result_saved"):
        return True

    if not state.get("database_session_id"):
        state["save_error"] = "Missing assessment session"
        return False

    if "duration_ms" not in state:

        started_at = state.get(
            "started_at", monotonic()
        )

        state["duration_ms"] = int(
            (monotonic() - started_at) * 1000
        )

    try:

        save_linearisation_result(
            session_id=state["database_session_id"],
            task=task,
            answers=state["answers"],
            result=result,
            duration_ms=state["duration_ms"]
        )

    except Exception as error:

        state["save_error"] = type(error).__name__

        return False

    state["result_saved"] = True
    state["save_error"] = None

    return True
