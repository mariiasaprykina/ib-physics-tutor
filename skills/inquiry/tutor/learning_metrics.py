from collections import defaultdict


def calculate_learning_metrics(rows):

    groups = defaultdict(list)

    for row in rows:

        if row.get("activity_type") not in (
            "learn", "practice"
        ):
            continue

        key = (
            row.get("skill_id"),
            row.get("activity_type"),
            row.get("question_id"),
            row.get("session_id"),
            row.get("content_version")
        )

        groups[key].append(row)

    attempted = len(groups)

    completed = 0
    independent = 0
    hint_tasks = 0
    error_tasks = 0
    recovered_tasks = 0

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

        relevant = (
            attempts
            if successful is None
            else attempts[:successful + 1]
        )

        used_hint = any(
            row.get("hint_used")
            for row in relevant
        )

        had_error = any(
            not row.get("is_correct")
            for row in relevant
        )

        if used_hint:
            hint_tasks += 1

        if had_error:
            error_tasks += 1

        if successful is None:
            continue

        completed += 1

        if had_error:
            recovered_tasks += 1

        if (
            successful == 0
            and attempts[0]["attempt_number"] == 1
            and not used_hint
        ):
            independent += 1

    def rate(numerator, denominator):

        if denominator == 0:
            return None

        return 100 * numerator / denominator

    return {
        "attempted_tasks": attempted,
        "completed_tasks": completed,
        "independent_successes": independent,
        "hint_tasks": hint_tasks,
        "error_tasks": error_tasks,
        "recovered_tasks": recovered_tasks,

        "completion_rate": rate(
            completed, attempted
        ),

        "independent_success_rate": rate(
            independent, completed
        ),

        "hint_dependency": rate(
            hint_tasks, attempted
        ),

        "error_recovery_rate": rate(
            recovered_tasks, error_tasks
        )
    }
