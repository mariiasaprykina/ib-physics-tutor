import unittest

from skills.data_analysis.dataset import (
    Variable,
    ExperimentalDataset
)

from skills.data_analysis.manual_fit import (
    evaluate_manual_line,
    evaluate_extreme_line,
    calculate_gradient_from_points,
    calculate_manual_gradient_uncertainty
)


def make_dataset():

    data = ExperimentalDataset(
        title="Linear experiment",
        x_variable=Variable("X", "x", "m"),
        y_variable=Variable("Y", "y", "s"),
        measurements=[]
    )

    for x in (0, 1, 2):
        data.add_measurement(
            x, 2 * x, 0, 0.5
        )

    return data


class TestManualFit(unittest.TestCase):

    def test_correct_line(self):

        result = evaluate_manual_line(
            make_dataset(), 2, 0
        )

        self.assertTrue(result.acceptable)
        self.assertEqual(result.coverage, 1)
        self.assertAlmostEqual(result.rmse, 0)

    def test_incorrect_line(self):

        result = evaluate_manual_line(
            make_dataset(), 5, 0
        )

        self.assertFalse(result.acceptable)
        self.assertGreater(
            len(result.missed_points), 0
        )

    def test_line_too_high(self):

        result = evaluate_manual_line(
            make_dataset(), 2, 3
        )

        self.assertIn(
            "line_too_high",
            result.feedback_codes
        )

    def test_line_too_low(self):

        result = evaluate_manual_line(
            make_dataset(), 2, -3
        )

        self.assertIn(
            "line_too_low",
            result.feedback_codes
        )

    def test_maximum_gradient(self):

        result = evaluate_extreme_line(
            make_dataset(),
            2.5,
            -0.5,
            "maximum"
        )

        self.assertTrue(result.acceptable)
        self.assertTrue(result.close_to_extreme)

    def test_minimum_gradient(self):

        result = evaluate_extreme_line(
            make_dataset(),
            1.5,
            0.5,
            "minimum"
        )

        self.assertTrue(result.close_to_extreme)

    def test_not_maximum_gradient(self):

        result = evaluate_extreme_line(
            make_dataset(),
            2,
            0,
            "maximum"
        )

        self.assertTrue(result.acceptable)
        self.assertFalse(result.close_to_extreme)

    def test_gradient_from_points(self):

        self.assertAlmostEqual(
            calculate_gradient_from_points(
                1, 2, 3, 6
            ),
            2
        )

    def test_vertical_line(self):

        with self.assertRaises(ValueError):

            calculate_gradient_from_points(
                1, 2, 1, 6
            )

    def test_gradient_uncertainty(self):

        self.assertAlmostEqual(
            calculate_manual_gradient_uncertainty(
                1.5, 2.5
            ),
            0.5
        )

    def test_reversed_gradients(self):

        with self.assertRaises(ValueError):

            calculate_manual_gradient_uncertainty(
                2.5, 1.5
            )


if __name__ == "__main__":
    unittest.main()
