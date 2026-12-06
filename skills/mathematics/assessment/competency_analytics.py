from skills.progress.scoring import validate_score

from skills.mathematics.assessment.competencies import (
    ASSESSMENT_COMPETENCIES
)


def analyse_competencies(attempts, sessions):

    completed_ids = {
        session["id"]
        for session in sessions
        if session.get("status") == "completed"
        and session.get("skill_id") == "T3.27"
    }

    results = []

    for competency in ASSESSMENT_COMPETENCIES.values():

        rows = [
            row for row in attempts
            if row.get("skill_id") == "T3.27"
            and row.get("activity_type") == "assessment"
            and row.get("session_id") in completed_ids
            and row.get("competency_id") == competency["id"]
            and row.get("score_awarded") is not None
            and row.get("score_maximum") is not None
        ]

        awarded = 0
        maximum = 0

        for row in rows:

            score, possible = validate_score(
                row["score_awarded"],
                row["score_maximum"]
            )

            awarded += score
            maximum += possible

        results.append({
            "competency_id": competency["id"],
            "title": competency["title"],
            "observations": len(rows),
            "score": awarded,
            "maximum": maximum,
            "percentage": (
                round(awarded / maximum * 100, 1)
                if maximum else None
            )
        })

    return results
