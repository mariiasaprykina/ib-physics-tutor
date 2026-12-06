import unittest

from skills.inquiry.localization.formula_protection import (
    protect_formulas,
    restore_formulas
)


class ExtendedFormulaProtectionTests(unittest.TestCase):

    def check_protection(self, original, expected):

        protected, mapping = protect_formulas(original)

        self.assertIn(expected, mapping.values())
        self.assertNotIn(expected, protected)

        self.assertEqual(
            restore_formulas(protected, mapping),
            original
        )

    def test_period_formula(self):
        self.check_protection(
            "Calculate T = t/N.",
            "T = t/N"
        )

    def test_newton_formula(self):
        self.check_protection(
            "Use F = ma.",
            "F = ma"
        )

    def test_ideal_gas(self):
        self.check_protection(
            "Apply pV = nRT.",
            "pV = nRT"
        )

    def test_length_unit(self):
        self.check_protection(
            "Length (m)",
            "(m)"
        )

    def test_acceleration_unit(self):
        self.check_protection(
            "Acceleration (m/s²)",
            "(m/s²)"
        )

    def test_millimetres(self):
        self.check_protection(
            "Extension (mm)",
            "(mm)"
        )

    def test_multiple_units(self):

        original = "Length (m), Period (s)"

        protected, mapping = protect_formulas(original)

        self.assertEqual(
            len(mapping),
            2
        )

        self.assertEqual(
            restore_formulas(protected, mapping),
            original
        )

    def test_missing_token(self):

        protected, mapping = protect_formulas(
            "Length (m)"
        )

        with self.assertRaises(ValueError):

            restore_formulas(
                "Length",
                mapping
            )

    def test_duplicated_token(self):

        protected, mapping = protect_formulas(
            "Length (m)"
        )

        with self.assertRaises(ValueError):

            restore_formulas(
                protected + protected,
                mapping
            )

    def test_normal_text(self):

        original = "Research question (optional)"

        protected, mapping = protect_formulas(original)

        self.assertEqual(protected, original)
        self.assertEqual(mapping, {})


if __name__ == "__main__":
    unittest.main()
