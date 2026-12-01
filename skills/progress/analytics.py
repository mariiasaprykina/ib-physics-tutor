from collections import defaultdict


def group_attempts(rows):

    groups = defaultdict(list)

    for row in rows:

        key = (
            row["skill_id"],
            row["activity_type"],
            row["question_id"],
            row["session_id"],
            row.get("content_version", "1.0")
        )

        groups[key].append(row)

    for attempts in groups.values():

        attempts.sort(
            key=lambda r: r["attempt_number"]
        )

    return groups


def percentage(numerator, denominator):

    if denominator == 0:
        return None

    return round(
        100 * numerator / denominator, 1
    )


def calculate_metrics(rows):

    groups = group_attempts(rows)

    total = len(groups)

    solved = 0
    independent = 0
    first_correct = 0
    first_total = 0
    attempts_to_solve = []
    hints = 0

    for attempts in groups.values():

        first = attempts[0]

        if first["attempt_number"] == 1:

            first_total += 1

            if first["is_correct"]:
                first_correct += 1

        if any(a["hint_used"] for a in attempts):
            hints += 1

        for index, attempt in enumerate(attempts):

            if not attempt["is_correct"]:
                continue

            solved += 1

            attempts_to_solve.append(
                attempt["attempt_number"]
            )

            used_hint = any(
                a["hint_used"]
                for a in attempts[:index + 1]
            )

            if not used_hint:
                independent += 1

            break

    return {
        "total_attempts": len(rows),
        "question_sessions": total,
        "solved_sessions": solved,

        "unique_solved": len({
            r["question_id"]
            for r in rows
            if r["is_correct"]
        }),

        "first_attempt_accuracy": percentage(
            first_correct, first_total
        ),

        "completion_rate": percentage(
            solved, total
        ),

        "without_hints": percentage(
            independent, solved
        ),

        "hint_usage": percentage(
            hints, total
        ),

        "average_attempts_to_solve": (
            round(
                sum(attempts_to_solve)
                / len(attempts_to_solve),
                2
            )
            if attempts_to_solve
            else None
        )
    }


def competency_profile(rows, questions):

    result = []

    for question in questions:

        attempts = [
            row for row in rows
            if row["question_id"] == question["id"]
            and row.get("content_version", "1.0")
            == question.get("content_version", "1.0")
        ]

        groups = group_attempts(attempts)

        status = "Not attempted"

        if attempts:
            status = "In progress"

        for group in groups.values():

            for index, attempt in enumerate(group):

                if not attempt["is_correct"]:
                    continue

                assisted = any(
                    a["hint_used"]
                    for a in group[:index + 1]
                )

                if assisted:

                    if status == "In progress":
                        status = "With assistance"

                elif attempt["attempt_number"] == 1:

                    status = "Independent"

                elif status != "Independent":

                    status = "Solved after retry"

                break

        result.append({
            "question_id": question["id"],
            "competency_id": question["competency_id"],
            "competency": question["competency"],
            "status": status,
            "attempts": len(attempts)
        })

    return result


def daily_activity(rows):

    days = defaultdict(
        lambda: {
            "correct": 0,
            "incorrect": 0
        }
    )

    for row in rows:

        day = row["created_at"][:10]

        key = (
            "correct"
            if row["is_correct"]
            else "incorrect"
        )

        days[day][key] += 1

    return [
        {"date": day, **values}
        for day, values in sorted(days.items())
    ]
