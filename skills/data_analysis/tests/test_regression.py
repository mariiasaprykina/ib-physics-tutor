import unittest

from skills.data_analysis.dataset import (
    Variable,
    ExperimentalDataset
)

from skills.data_analysis.regression import (
    linear_regression
)


def make_dataset(points):

    dataset = ExperimentalDataset(
        title="Test dataset",
        x_variable=Variable("X", "x", "m"),
        y_variable=Variable("Y", "y", "s"),
        measurements=[]
    )

    for x, y in points:
        dataset.add_measurement(x, y)

    return dataset


class TestLinearRegression(unittest.TestCase):

    def test_exact_linear_relationship(self):

        dataset = make_dataset([
            (1, 3), (2, 5), (3, 7), (4, 9)
        ])

        result = linear_regression(dataset)

        self.assertAlmostEqual(result.slope, 2)
        self.assertAlmostEqual(result.intercept, 1)
        self.assertAlmostEqual(result.r_squared, 1)

    def test_negative_slope(self):

        dataset = make_dataset([
            (1, 8), (2, 6), (3, 4)
        ])

        result = linear_regression(dataset)

        self.assertAlmostEqual(result.slope, -2)
        self.assertAlmostEqual(result.intercept, 10)

    def test_prediction(self):

        dataset = make_dataset([
            (1, 3), (2, 5), (3, 7)
        ])

        result = linear_regression(dataset)

        self.assertAlmostEqual(
            result.predict(10), 21
        )

    def test_residuals(self):

        dataset = make_dataset([
            (1, 3), (2, 5), (3, 7)
        ])

        result = linear_regression(dataset)

        for residual in result.residuals:
            self.assertAlmostEqual(residual, 0)

    def test_insufficient_data(self):

        dataset = make_dataset([(1, 2)])

        with self.assertRaises(ValueError):
            linear_regression(dataset)

    def test_constant_x(self):

        dataset = make_dataset([
            (1, 2), (1, 3), (1, 4)
        ])

        with self.assertRaises(ValueError):
            linear_regression(dataset)

    def test_constant_y(self):

        dataset = make_dataset([
            (1, 5), (2, 5), (3, 5)
        ])

        result = linear_regression(dataset)

        self.assertAlmostEqual(result.slope, 0)
        self.assertIsNone(result.r_squared)

    def test_two_points_uncertainty(self):

        dataset = make_dataset([
            (1, 2), (2, 4)
        ])

        result = linear_regression(dataset)

        self.assertIsNone(result.slope_uncertainty)
        self.assertIsNone(result.intercept_uncertainty)

    def test_noisy_data(self):

        dataset = make_dataset([
            (1, 2.1),
            (2, 3.9),
            (3, 6.2),
            (4, 7.8)
        ])

        result = linear_regression(dataset)

        self.assertGreater(
            result.slope_uncertainty, 0
        )

        self.assertGreater(result.r_squared, 0.95)
        self.assertLess(result.r_squared, 1)

    def test_serialization(self):

        dataset = make_dataset([
            (1, 2), (2, 4), (3, 6)
        ])

        result = linear_regression(dataset)
        data = result.to_dict()

        self.assertEqual(data["sample_size"], 3)
        self.assertAlmostEqual(data["slope"], 2)


if __name__ == "__main__":
    unittest.main()
