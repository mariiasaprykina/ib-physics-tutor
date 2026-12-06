import unittest

from skills.data_analysis.dataset import (
    Variable,
    ExperimentalDataset
)

from skills.data_analysis.uncertainty import (
    calculate_gradient_uncertainty,
    is_acceptable_line
)


def make_dataset(points):

    dataset = ExperimentalDataset(
        title="Test",
        x_variable=Variable("X", "x", "m"),
        y_variable=Variable("Y", "y", "s"),
        measurements=[]
    )

    for point in points:
        dataset.add_measurement(*point)

    return dataset


class TestGradientUncertainty(unittest.TestCase):

    def test_exact_bounds(self):

        data = make_dataset([
            (0, 0, 0, 0.5),
            (2, 4, 0, 0.5)
        ])

        result = calculate_gradient_uncertainty(data)

        self.assertAlmostEqual(
            result.minimum_gradient, 1.5
        )

        self.assertAlmostEqual(
            result.maximum_gradient, 2.5
        )

        self.assertAlmostEqual(
            result.gradient_uncertainty, 0.5
        )

    def test_negative_gradient(self):

        data = make_dataset([
            (0, 4, 0, 0.5),
            (2, 0, 0, 0.5)
        ])

        result = calculate_gradient_uncertainty(data)

        self.assertAlmostEqual(
            result.minimum_gradient, -2.5
        )

        self.assertAlmostEqual(
            result.maximum_gradient, -1.5
        )

    def test_acceptable_line(self):

        data = make_dataset([
            (1, 2, 0.1, 0.2),
            (2, 4, 0.1, 0.2),
            (3, 6, 0.1, 0.2)
        ])

        self.assertTrue(
            is_acceptable_line(data, 2, 0)
        )

    def test_unacceptable_line(self):

        data = make_dataset([
            (1, 2, 0.1, 0.2),
            (2, 4, 0.1, 0.2)
        ])

        self.assertFalse(
            is_acceptable_line(data, 5, 0)
        )

    def test_no_feasible_line(self):

        data = make_dataset([
            (0, 0, 0, 0.01),
            (1, 10, 0, 0.01),
            (2, 0, 0, 0.01)
        ])

        with self.assertRaises(ValueError):
            calculate_gradient_uncertainty(data)

    def test_missing_uncertainties(self):

        data = make_dataset([
            (1, 2, None, None),
            (2, 4, None, None)
        ])

        with self.assertRaises(ValueError):
            calculate_gradient_uncertainty(data)

    def test_horizontal_uncertainty(self):

        data = make_dataset([
            (0, 0, 0.1, 0),
            (2, 4, 0.1, 0)
        ])

        result = calculate_gradient_uncertainty(data)

        self.assertAlmostEqual(
            result.minimum_gradient, 4 / 2.2
        )

        self.assertAlmostEqual(
            result.maximum_gradient, 4 / 1.8
        )

    def test_unbounded_gradient(self):

        data = make_dataset([
            (1, 2, 1, 0.1),
            (2, 4, 1, 0.1)
        ])

        with self.assertRaises(ValueError):
            calculate_gradient_uncertainty(data)


if __name__ == "__main__":
    unittest.main()
