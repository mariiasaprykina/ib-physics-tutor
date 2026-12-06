import unittest

from skills.data_analysis.assessment import (
    assess_linearization,
    assess_numeric_answer,
    assess_gradient_uncertainty,
    summarize_assessment
)

from skills.data_analysis.scenarios import (
    get_scenario
)

from skills.data_analysis.transformations import (
    Transformation as T
)


class TestAssessment(unittest.TestCase):

    def test_pendulum_linearization(self):

        scenario = get_scenario(
            "Simple pendulum"
        )

        result = assess_linearization(
            T.IDENTITY,
            T.SQUARE,
            scenario["accepted_pairs"]
        )

        self.assertTrue(result.correct)

    def test_alternative_linearization(self):

        scenario = get_scenario(
            "Simple pendulum"
        )

        result = assess_linearization(
            T.SQRT,
            T.IDENTITY,
            scenario["accepted_pairs"]
        )

        self.assertTrue(result.correct)

    def test_wrong_linearization(self):

        scenario = get_scenario(
            "Simple pendulum"
        )

        result = assess_linearization(
            T.IDENTITY,
            T.IDENTITY,
            scenario["accepted_pairs"]
        )

        self.assertFalse(result.correct)

    def test_numeric_correct(self):

        result = assess_numeric_answer(
            "GA.04", 4.01, 4.0
        )

        self.assertTrue(result.correct)

    def test_numeric_wrong(self):

        result = assess_numeric_answer(
            "GA.04", 5.0, 4.0
        )

        self.assertFalse(result.correct)

    def test_uncertainty(self):

        result = assess_gradient_uncertainty(
            0.2, 3.8, 4.2
        )

        self.assertTrue(result.correct)

    def test_summary(self):

        results = [
            assess_numeric_answer(
                "GA.04", 4, 4
            ),
            assess_numeric_answer(
                "GA.05", 3, 0
            )
        ]

        summary = summarize_assessment(
            results
        )

        self.assertEqual(
            summary["percentage"], 50
        )

    def test_empty_summary(self):

        self.assertIsNone(
            summarize_assessment([])[
                "percentage"
            ]
        )


if __name__ == "__main__":
    unittest.main()
