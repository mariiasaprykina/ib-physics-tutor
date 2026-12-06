import unittest

from skills.mathematics.assessment.competency_analytics import (
    analyse_competencies
)

from skills.mathematics.assessment.revision import (
    recommend_revision
)


class TestLinearisationAnalytics(unittest.TestCase):

    def setUp(self):

        self.sessions = [
            {
                "id": "completed-1",
                "skill_id": "T3.27",
                "status": "completed"
            },
            {
                "id": "unfinished-1",
                "skill_id": "T3.27",
                "status": "in_progress"
            }
        ]

    def make_attempt(self, session_id, score):

        return {
            "skill_id": "T3.27",
            "activity_type": "assessment",
            "session_id": session_id,
            "competency_id": "T3.27.A04",
            "score_awarded": score,
            "score_maximum": 2
        }

    def test_completed_only(self):

        attempts = [
            self.make_attempt("completed-1", 2),
            self.make_attempt("unfinished-1", 0)
        ]

        results = analyse_competencies(
            attempts, self.sessions
        )

        units = next(
            row for row in results
            if row["competency_id"] == "T3.27.A04"
        )

        self.assertEqual(units["percentage"], 100)
        self.assertEqual(units["observations"], 1)

    def test_no_evidence(self):

        results = analyse_competencies(
            [], self.sessions
        )

        self.assertTrue(
            all(
                row["percentage"] is None
                for row in results
            )
        )

    def test_revision_priority(self):

        attempts = [
            self.make_attempt("completed-1", 0)
        ]

        results = analyse_competencies(
            attempts, self.sessions
        )

        recommendations = recommend_revision(results)

        self.assertEqual(len(recommendations), 1)
        self.assertEqual(
            recommendations[0]["priority"], "high"
        )

    def test_no_unnecessary_revision(self):

        attempts = [
            self.make_attempt("completed-1", 2)
        ]

        results = analyse_competencies(
            attempts, self.sessions
        )

        self.assertEqual(
            recommend_revision(results), []
        )


if __name__ == "__main__":
    unittest.main()
