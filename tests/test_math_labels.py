import unittest

from skills.data_analysis.math_labels import (
    format_transformed_symbol
)


class MathLabelsTests(unittest.TestCase):

    def test_identity(self):
        self.assertEqual(
            format_transformed_symbol("t", "IDENTITY"),
            "t"
        )

    def test_square(self):
        self.assertEqual(
            format_transformed_symbol("T", "SQUARE"),
            "{T}^2"
        )

    def test_square_root(self):
        self.assertEqual(
            format_transformed_symbol("L", "SQRT"),
            r"\sqrt{L}"
        )

    def test_reciprocal(self):
        self.assertEqual(
            format_transformed_symbol("V", "RECIPROCAL"),
            r"\frac{1}{V}"
        )

    def test_logarithm(self):
        self.assertEqual(
            format_transformed_symbol("A", "LN", "A_0"),
            r"\ln\left(\frac{A}{A_0}\right)"
        )

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            format_transformed_symbol("x", "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
