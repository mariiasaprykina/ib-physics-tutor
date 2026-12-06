import unittest

from skills.mathematics.assessment.persistence import (
    build_assessment_records,
    extract_competency_answer
)


class TestLinearisationPersistence(unittest.TestCase):

    def setUp(self):

        self.task = {
            "id": "LIN-A01"
        }

        self.answers = {
            "independent": "Speed",
            "dependent": "Centripetal force",
            "controlled": ["Mass", "Radius"],
            "pair": ["Square", "Original"],
            "x_unit": "m²/s²",
            "y_unit": "N",
            "gradient": "m/r",
            "calculation": 0.2,
            "intercept": "zero_theoretical_intercept"
        }

        self.result = {
            "scores": {
                "variables": 2,
                "controlled": 1,
                "transformation": 2,
                "units": 1,
                "gradient": 2,
                "calculation": 3,
                "intercept": 1
            },
            "maximum": {
                "variables": 2,
                "controlled": 2,
                "transformation": 2,
                "units": 2,
                "gradient": 2,
                "calculation": 3,
                "intercept": 2
            },
            "total": 12,
            "max_score": 15
        }

    def test_record_count(self):

        records = build_assessment_records(
            self.task,
            self.answers,
            self.result
        )

        self.assertEqual(len(records), 7)

    def test_total_score(self):

        records = build_assessment_records(
            self.task,
            self.answers,
            self.result
        )

        self.assertEqual(
            sum(r["score_awarded"] for r in records),
            12
        )

    def test_maximum_score(self):

        records = build_assessment_records(
            self.task,
            self.answers,
            self.result
        )

        self.assertEqual(
            sum(r["score_maximum"] for r in records),
            15
        )

    def test_unique_question_ids(self):

        records = build_assessment_records(
            self.task,
            self.answers,
            self.result
        )

        ids = [r["question_id"] for r in records]

        self.assertEqual(len(ids), len(set(ids)))

    def test_invalid_total(self):

        self.result["total"] = 15

        with self.assertRaises(ValueError):

            build_assessment_records(
                self.task,
                self.answers,
                self.result
            )

    def test_invalid_score(self):

        self.result["scores"]["variables"] = 3

        with self.assertRaises(ValueError):

            build_assessment_records(
                self.task,
                self.answers,
                self.result
            )

    def test_variable_answers(self):

        result = extract_competency_answer(
            self.answers,
            "variables"
        )

        self.assertEqual(
            result["independent"],
            "Speed"
        )

        self.assertEqual(
            result["dependent"],
            "Centripetal force"
        )


if __name__ == "__main__":
    unittest.main()
