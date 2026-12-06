import unittest

from skills.inquiry.localization.formula_protection import (
    protect_formulas,
    restore_formulas,
)

from skills.inquiry.localization.validation import (
    validate_translation,
)


class StandaloneMathProtectionTests(unittest.TestCase):

    def test_pi_squared(self):

        original = "4π² divided by gravitational acceleration"

        text, mapping = protect_formulas(original)

        self.assertIn("4π²", mapping.values())
        self.assertNotIn("4π²", text)

        self.assertEqual(
            restore_formulas(text, mapping),
            original
        )

    def test_gas_expression(self):

        text, mapping = protect_formulas(
            "Reciprocal of nRT"
        )

        self.assertIn("nRT", mapping.values())

    def test_coefficient_of_determination(self):

        text, mapping = protect_formulas("R² value")

        self.assertIn("R²", mapping.values())

    def test_two_pi(self):

        text, mapping = protect_formulas(
            "2π divided by the square root of g"
        )

        self.assertIn("2π", mapping.values())

    def test_multiple_expressions(self):

        original = "Compare 4π² and 2π"

        text, mapping = protect_formulas(original)

        self.assertEqual(len(mapping), 2)

        self.assertEqual(
            restore_formulas(text, mapping),
            original
        )

    def test_unexpected_placeholder(self):

        errors = validate_translation(
            "Calculate the gradient",
            "Calculate {gradient}"
        )

        self.assertIn(
            "Placeholders changed",
            errors
        )


if __name__ == "__main__":
    unittest.main()
