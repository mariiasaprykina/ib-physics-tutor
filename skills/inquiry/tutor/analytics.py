from collections import Counter
from statistics import median


def analyze_tutor_events(rows):

    assistance_types = Counter(
        row["assistance_type"]
        for row in rows
    )

    modes = Counter(
        row["learning_mode"]
        for row in rows
    )

    skills = Counter(
        row["skill_id"]
        for row in rows
    )

    sessions = {
        row["session_id"]
        for row in rows
    }

    response_times = [
        row["response_time_ms"]
        for row in rows
        if row.get("response_time_ms") is not None
    ]

    with_draft = sum(
        bool(row.get("draft_present"))
        for row in rows
    )

    total = len(rows)

    return {
        "total_requests": total,
        "unique_skills": len(skills),
        "unique_sessions": len(sessions),

        "learn_requests": modes.get("learn", 0),
        "practice_requests": modes.get("practice", 0),

        "assistance_types": dict(assistance_types),
        "skills": dict(skills),

        "requests_with_draft": with_draft,

        "draft_percentage": (
            100 * with_draft / total
            if total else 0
        ),

        "average_requests_per_session": (
            total / len(sessions)
            if sessions else 0
        ),

        "median_response_time_ms": (
            median(response_times)
            if response_times else None
        )
    }
