from skills.progress.scoring import validate_score


def build_assessment_history(sessions):

    history = []

    for session in sessions:

        if session.get("skill_id") != "T3.27":
            continue

        if session.get("status") != "completed":
            continue

        if session.get("total_score") is None:
            continue

        if session.get("maximum_score") is None:
            continue

        total, maximum = validate_score(
            session["total_score"],
            session["maximum_score"]
        )

        history.append({
            "session_id": session["id"],
            "task_id": session.get("task_id"),
            "physics_level": session.get("physics_level"),
            "total_score": total,
            "maximum_score": maximum,
            "percentage": round(
                total / maximum * 100, 1
            ),
            "duration_ms": session.get("duration_ms"),
            "rubric_version": session.get("rubric_version"),
            "completed_at": session.get("completed_at")
        })

    history.sort(
        key=lambda row: row["completed_at"] or ""
    )

    return history


def calculate_history_metrics(history):

    if not history:
        return {
            "completed": 0,
            "latest": None,
            "best": None,
            "average": None,
            "change": None
        }

    percentages = [
        row["percentage"]
        for row in history
    ]

    return {
        "completed": len(history),
        "latest": percentages[-1],
        "best": max(percentages),
        "average": round(
            sum(percentages) / len(percentages), 1
        ),
        "change": (
            round(percentages[-1] - percentages[0], 1)
            if len(percentages) > 1
            else None
        )
    }
