import random
from uuid import uuid4
from time import monotonic


LEVELS = {
    1: [10],
    2: [5],
    3: [1],
    4: [1, 2, 5, 10]
}


def generate_ruler_task(level=1):

    if level not in LEVELS:
        raise ValueError("Invalid difficulty level")

    division = random.choice(LEVELS[level])

    start = random.randint(
        0, 30 // division
    ) * division

    length = random.randint(
        20 // division,
        60 // division
    ) * division

    end = start + length

    return {
        "session_id": str(uuid4()),
        "level": level,
        "division": division,
        "start": start,
        "end": end,
        "length": length,
        "reading_bound": division / 2,
        "length_bound": division,
        "percentage_bound": (
            100 * division / length
        ),
        "attempts": 0,
        "hint_used": False,
        "solved": False,
        "started_at": monotonic(),
        "feedback": None,
        "pending": None
    }


def get_task_fields(task):

    level = task["level"]

    fields = []

    if level == 4:

        fields.append((
            "division",
            "Scale division (mm)",
            task["division"],
            "LEN.02"
        ))

    fields.extend([
        (
            "initial",
            "Initial reading (mm)",
            task["start"],
            "LEN.02"
        ),
        (
            "final",
            "Final reading (mm)",
            task["end"],
            "LEN.02"
        )
    ])

    if level >= 2:

        fields.append((
            "length",
            "Object length (mm)",
            task["length"],
            "LEN.03"
        ))

    if level >= 3:

        fields.append((
            "absolute_bound",
            "Absolute rounding bound (mm)",
            task["length_bound"],
            "LEN.04"
        ))

    if level == 4:

        fields.append((
            "percentage_bound",
            "Percentage rounding bound (%)",
            task["percentage_bound"],
            "LEN.05"
        ))

    return fields
