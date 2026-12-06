import unittest

from skills.mathematics.assessment.latex_formatter import (
    format_math_option,
    format_unit_option,
)

from skills.mathematics.assessment.options import (
    GRADIENT_OPTIONS,
    UNIT_OPTIONS,
)


class AssessmentLatexTests(unittest.TestCase):

    def test_fraction(self):
        self.assertEqual(
            format_math_option("m/r"),
            r"$\frac{m}{r}$"
        )

    def test_square_root(self):
        self.assertEqual(
            format_math_option("sqrt(m/r)"),
            r"$\sqrt{\frac{m}{r}}$"
        )

    def test_all_gradient_options(self):

        for task_id, options in GRADIENT_OPTIONS.items():

            for option in options:

                with self.subTest(
                    task=task_id,
                    option=option
                ):

                    result = format_math_option(option)

                    self.assertTrue(result.startswith("$"))
                    self.assertTrue(result.endswith("$"))

    def test_all_unit_options(self):

        for option in UNIT_OPTIONS:

            if option == "dimensionless":
                continue

            with self.subTest(option=option):

                result = format_unit_option(option)

                self.assertTrue(result.startswith("$"))
                self.assertTrue(result.endswith("$"))

    def test_unknown_text_preserved(self):

        self.assertEqual(
            format_math_option("Unknown text"),
            "Unknown text"
        )


if __name__ == "__main__":
    unittest.main()
