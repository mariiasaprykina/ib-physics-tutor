from .assessment_config import GRAPH_SKILLS


CONCEPTUAL_SKILLS = {"GA.08", "GA.10"}


def get_normalized_results(attempt):

    scores = {}

    for result in attempt.get("results", []):

        correct = result.get("correct")

        if correct is not None:

            scores[result["skill_id"]] = (
                100.0 if correct else 0.0
            )

    conceptual = (
        attempt.get("conceptual_assessment") or {}
    )

    for result in conceptual.get("results", []):

        maximum = result.get("max_score", result.get("maximum_score", 0))

        if maximum > 0:

            scores[result["skill_id"]] = (
                100 * result["score"] / maximum
            )

    return scores


def build_skill_profile(history):

    profile = {}

    for skill_id, skill in GRAPH_SKILLS.items():

        values = []

        for attempt in history:

            scores = get_normalized_results(attempt)

            if skill_id in scores:
                values.append(scores[skill_id])

        profile[skill_id] = {

            "title": skill["title"],

            "category": skill["category"],

            "assessment_type": (
                "conceptual"
                if skill_id in CONCEPTUAL_SKILLS
                else "structured"
            ),

            "attempts": len(values),

            "average": (
                sum(values) / len(values)
                if values else None
            ),

            "latest": (
                values[-1] if values else None
            ),

            "best": (
                max(values) if values else None
            ),

            "change": (
                values[-1] - values[0]
                if len(values) >= 2 else None
            ),

            "history": values
        }

    return profile


def calculate_domain_scores(profile):

    result = {}

    for domain in ("structured", "conceptual"):

        skills = [
            skill for skill in profile.values()
            if skill["assessment_type"] == domain
        ]

        values = [
            skill["latest"]
            for skill in skills
            if skill["latest"] is not None
        ]

        result[domain] = {

            "score": (
                sum(values) / len(values)
                if values else None
            ),

            "assessed_skills": len(values),

            "total_skills": len(skills)
        }

    return result
