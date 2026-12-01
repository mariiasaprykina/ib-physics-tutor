from collections import defaultdict
from statistics import mean, median


LEVEL_FIELDS = {
    1: {"initial", "final"},
    2: {"initial", "final", "length"},
    3: {
        "initial", "final", "length",
        "absolute_bound"
    },
    4: {
        "division", "initial", "final",
        "length", "absolute_bound",
        "percentage_bound"
    }
}


FIELD_NAMES = {
    "division": "Scale interpretation",
    "initial": "Initial reading",
    "final": "Final reading",
    "length": "Length calculation",
    "absolute_bound": "Absolute rounding bound",
    "percentage_bound": "Percentage rounding bound"
}


def percentage(numerator, denominator):

    if not denominator:
        return None

    return round(
        100 * numerator / denominator, 1
    )


def practice_history(rows, skill_id="T1.01"):

    grouped = defaultdict(
        lambda: defaultdict(dict)
    )

    for row in rows:

        if (
            row["skill_id"] != skill_id
            or row["activity_type"] != "practice"
            or row["content_version"] != "2.0"
        ):
            continue

        answer = row.get("selected_answer")

        if not isinstance(answer, dict):
            continue

        level = answer.get("level")

        if level not in LEVEL_FIELDS:
            continue

        prefix = f"LEN-PR-L{level}-"

        question_id = row["question_id"]

        if not question_id.startswith(prefix):
            continue

        field = question_id[len(prefix):]

        if field not in LEVEL_FIELDS[level]:
            continue

        key = (
            row["user_id"],
            row["session_id"],
            level
        )

        grouped[key][
            row["attempt_number"]
        ][field] = row

    history = []

    for key, attempts in grouped.items():

        user_id, session_id, level = key

        valid_attempts = [
            (number, fields)
            for number, fields in sorted(
                attempts.items()
            )
            if set(fields) == LEVEL_FIELDS[level]
        ]

        if not valid_attempts:
            continue

        first = next(
            (
                fields
                for number, fields in valid_attempts
                if number == 1
            ),
            None
        )

        solved_attempt = next(
            (
                number
                for number, fields in valid_attempts
                if all(
                    row["is_correct"]
                    for row in fields.values()
                )
            ),
            None
        )

        relevant = [
            row
            for number, fields in attempts.items()
            if solved_attempt is None
            or number <= solved_attempt
            for row in fields.values()
        ]

        hint_used = any(
            row["hint_used"]
            for row in relevant
        )

        times = [
            row["response_time_ms"]
            for row in attempts.get(
                solved_attempt, {}
            ).values()
            if row.get("response_time_ms") is not None
        ]

        history.append({
            "session_id": session_id,
            "level": level,
            "solved": solved_attempt is not None,
            "attempts_to_solve": solved_attempt,
            "first_correct": (
                all(
                    row["is_correct"]
                    for row in first.values()
                )
                if first is not None else None
            ),
            "hint_used": hint_used,
            "first_fields": first or {},
            "response_time_ms": (
                max(times) if times else None
            )
        })

    return history


def practice_metrics(history):

    solved = [
        item for item in history
        if item["solved"]
    ]

    first = [
        item for item in history
        if item["first_correct"] is not None
    ]

    times = [
        item["response_time_ms"] / 1000
        for item in solved
        if item["response_time_ms"] is not None
    ]

    return {
        "attempted": len(history),
        "completed": len(solved),
        "first_accuracy": percentage(
            sum(
                item["first_correct"]
                for item in first
            ),
            len(first)
        ),
        "without_hints": percentage(
            sum(
                not item["hint_used"]
                for item in solved
            ),
            len(solved)
        ),
        "average_attempts": (
            round(mean(
                item["attempts_to_solve"]
                for item in solved
            ), 2)
            if solved else None
        ),
        "median_time": (
            round(median(times), 1)
            if times else None
        ),
        "completion_rate": percentage(
            len(solved), len(history)
        )
    }


def field_performance(history):

    result = []

    for field, label in FIELD_NAMES.items():

        answers = [
            item["first_fields"][field]
            for item in history
            if field in item["first_fields"]
        ]

        correct = sum(
            row["is_correct"]
            for row in answers
        )

        result.append({
            "field": field,
            "label": label,
            "correct": correct,
            "total": len(answers),
            "accuracy": percentage(
                correct, len(answers)
            )
        })

    return result
