from .assessment_config import GRAPH_SKILLS


def calculate_assessment_metrics(results):

    evaluated = [
        item for item in results
        if item.get("correct") is not None
    ]

    correct = sum(
        item["correct"] is True
        for item in evaluated
    )

    total = len(evaluated)

    assessed_ids = {
        item["skill_id"]
        for item in evaluated
    }

    return {

        "total_skills": len(GRAPH_SKILLS),

        "evaluated_skills": len(assessed_ids),

        "correct": correct,

        "incorrect": total - correct,

        "accuracy": (
            100 * correct / total
            if total
            else None
        ),

        "coverage": (
            100 * len(assessed_ids)
            / len(GRAPH_SKILLS)
        )
    }
