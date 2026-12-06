from datetime import datetime, timezone


CONTENT_VERSION = "1.0"


def build_assessment_result(
    state,
    task,
    result,
    level,
):

    return {
        "assessment_id": state["run_id"],
        "skill_id": "T3.27",
        "task_id": task["id"],
        "physics_level": level,
        "task_level": task["level"],
        "answers": dict(state["answers"]),
        "competency_scores": dict(result["scores"]),
        "competency_maximum": dict(result["maximum"]),
        "total_score": result["total"],
        "max_score": result["max_score"],
        "percentage": result["percentage"],
        "duration_ms": state.get("duration_ms"),
        "rubric_version": result["rubric_version"],
        "content_version": CONTENT_VERSION,
        "completed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "assessment_mode": "independent",
    }
