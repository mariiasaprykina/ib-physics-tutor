from collections import defaultdict


def assessment_history(sessions, rows):

    grouped = defaultdict(list)

    for row in rows:

        if row["activity_type"] == "assessment":

            grouped[row["session_id"]].append(row)

    history = []

    for session in sessions:

        if session["status"] != "completed":
            continue

        answers = [
            row for row in grouped[session["id"]]
            if row["skill_id"] == session["skill_id"]
            and row["content_version"]
                == session["content_version"]
            and row["attempt_number"] == 1
        ]

        total = session["question_count"]

        unique_ids = {
            row["question_id"]
            for row in answers
        }

        if total <= 0:
            continue

        if len(answers) != total:
            continue

        if len(unique_ids) != total:
            continue

        correct = sum(
            bool(row["is_correct"])
            for row in answers
        )

        history.append({
            "session_id": session["id"],
            "date": session["completed_at"]
                or session["created_at"],
            "version": session["content_version"],
            "correct": correct,
            "total": total,
            "score": round(
                100 * correct / total, 1
            ),
            "answers": answers
        })

    history.sort(
        key=lambda item: (
            item["date"],
            item["session_id"]
        )
    )

    return history


def assessment_metrics(history):

    if not history:
        return None

    first = history[0]
    latest = history[-1]

    return {
        "completed": len(history),
        "first_score": first["score"],
        "latest_score": latest["score"],
        "best_score": max(
            item["score"]
            for item in history
        ),
        "score_change": round(
            100 * (
                latest["correct"] / latest["total"]
                - first["correct"] / first["total"]
            ),
            1
        ) if len(history) > 1 else None
    }


def assessment_competencies(answers):

    groups = defaultdict(
        lambda: {
            "correct": 0,
            "total": 0
        }
    )

    for answer in answers:

        key = answer["competency_id"]

        groups[key]["total"] += 1

        groups[key]["correct"] += int(
            answer["is_correct"]
        )

    return [
        {
            "competency_id": key,
            **values,
            "score": round(
                100 * values["correct"]
                / values["total"], 1
            )
        }
        for key, values in sorted(groups.items())
    ]


def early_assessment_history(sessions, rows):

    grouped = defaultdict(list)

    for row in rows:

        if row["activity_type"] == "assessment":

            grouped[row["session_id"]].append(row)

    history = []

    for session in sessions:

        if session["status"] != "finished_early":

            continue

        answers = [
            row
            for row in grouped[session["id"]]
            if row["skill_id"] == session["skill_id"]
            and row["user_id"] == session["user_id"]
            and row["content_version"]
                == session["content_version"]
            and row["attempt_number"] == 1
        ]

        total = session["question_count"]

        answered = len(answers)

        unique_ids = {
            row["question_id"]
            for row in answers
        }

        if total <= 0 or answered >= total:

            continue

        if len(unique_ids) != answered:

            continue

        correct = sum(
            bool(row["is_correct"])
            for row in answers
        )

        history.append({
            "session_id": session["id"],
            "date": session["completed_at"]
                or session["created_at"],
            "version": session["content_version"],
            "total": total,
            "answered": answered,
            "correct": correct,
            "incorrect": answered - correct,
            "unanswered": total - answered,
            "score": round(
                100 * correct / total, 1
            ),
            "accuracy": round(
                100 * correct / answered, 1
            ) if answered else None,
            "completion": round(
                100 * answered / total, 1
            ),
            "status": "finished_early"
        })

    return sorted(
        history,
        key=lambda item: (
            item["date"],
            item["session_id"]
        ),
        reverse=True
    )
