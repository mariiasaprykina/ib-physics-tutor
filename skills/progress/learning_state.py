from uuid import uuid4


def new_question_state():

    return {
        "session_id": str(uuid4()),
        "attempts": 0,
        "hint_used": False,
        "solved": False,
        "feedback": None,
        "selected_answer": None,
        "restored": False
    }


def restore_question_state(
    rows,
    skill_id,
    question_id,
    content_version="1.0"
):

    relevant = [
        row for row in rows
        if row["skill_id"] == skill_id
        and row["activity_type"] == "learn"
        and row["question_id"] == question_id
        and row["content_version"] == content_version
    ]

    if not relevant:
        return new_question_state()

    latest = max(
        relevant,
        key=lambda row: (
            row["created_at"],
            row["id"]
        )
    )

    session_id = latest["session_id"]

    attempts = sorted(
        [
            row for row in relevant
            if row["session_id"] == session_id
        ],
        key=lambda row: row["attempt_number"]
    )

    last = attempts[-1]

    return {
        "session_id": session_id,
        "attempts": last["attempt_number"],
        "hint_used": any(
            row["hint_used"]
            for row in attempts
        ),
        "solved": bool(last["is_correct"]),
        "feedback": bool(last["is_correct"]),
        "selected_answer": last["selected_answer"],
        "restored": True
    }


def completed_questions(rows, skill_id, questions):

    completed = set()

    for question in questions:

        question_id = question["id"]

        version = question.get(
            "content_version", "1.0"
        )

        if any(
            row["skill_id"] == skill_id
            and row["activity_type"] == "learn"
            and row["question_id"] == question_id
            and row["content_version"] == version
            and row["is_correct"]
            for row in rows
        ):

            completed.add(question_id)

    return completed
