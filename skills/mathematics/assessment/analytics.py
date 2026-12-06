from collections import defaultdict


def analyse_assessment_history(records):

    records = sorted(
        records,
        key=lambda row: row["completed_at"]
    )

    if not records:
        return None

    percentages = [
        row["percentage"]
        for row in records
    ]

    competencies = defaultdict(
        lambda: {"score": 0, "maximum": 0}
    )

    for row in records:

        for name, score in (
            row["competency_scores"].items()
        ):

            competencies[name]["score"] += score

            competencies[name]["maximum"] += (
                row["competency_maximum"][name]
            )

    competency_results = {}

    for name, values in competencies.items():

        maximum = values["maximum"]

        if maximum:

            competency_results[name] = round(
                values["score"] / maximum * 100,
                1
            )

    return {
        "completed_assessments": len(records),

        "unique_tasks": len({
            row["task_id"]
            for row in records
        }),

        "average_percentage": round(
            sum(percentages) / len(percentages),
            1
        ),

        "best_percentage": max(percentages),

        "latest_percentage": percentages[-1],

        "improvement": (
            round(percentages[-1] - percentages[0], 1)
            if len(records) > 1
            else None
        ),

        "competencies": competency_results,

        "history": records,
    }
