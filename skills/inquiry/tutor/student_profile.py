from collections import defaultdict

from skills.progress.repository import (
    get_skill_attempts
)


def build_student_profile(skill_id):

    rows = get_skill_attempts(skill_id)

    groups = defaultdict(list)

    for row in rows:

        if row.get("activity_type") not in (
            "learn", "practice"
        ):
            continue

        key = (
            row.get("activity_type"),
            row.get("question_id"),
            row.get("session_id"),
            row.get("content_version")
        )

        groups[key].append(row)

    completed = 0
    independent = 0

    for attempts in groups.values():

        attempts.sort(
            key=lambda row: row["attempt_number"]
        )

        successful = next(
            (
                index
                for index, row in enumerate(attempts)
                if row.get("is_correct")
            ),
            None
        )

        if successful is None:
            continue

        completed += 1

        if (
            successful == 0
            and attempts[0]["attempt_number"] == 1
            and not attempts[0].get("hint_used")
        ):
            independent += 1

    return {
        "completed_tasks": completed,
        "independent_successes": independent
    }
