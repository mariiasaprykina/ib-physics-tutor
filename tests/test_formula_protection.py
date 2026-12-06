import unittest

from skills.inquiry.localization.formula_protection import (
    protect_formulas,
    restore_formulas,
)


class FormulaProtectionTests(unittest.TestCase):

    def test_single_formula(self):
        source = r"Calculate $F=ma$."
        protected, mapping = protect_formulas(source)

        self.assertNotIn("$F=ma$", protected)

        self.assertEqual(
            restore_formulas(protected, mapping),
            source
        )

    def test_multiple_formulas(self):
        source = (
            r"From $-0.06\,\mathrm{N}$ "
            r"to $0.30\,\mathrm{N}$."
        )

        protected, mapping = protect_formulas(source)

        self.assertEqual(len(mapping), 2)

        self.assertEqual(
            restore_formulas(protected, mapping),
            source
        )

    def test_uncertainty(self):
        source = r"Intercept $c=(0.12\pm0.18)\,\mathrm{N}$."

        protected, mapping = protect_formulas(source)

        self.assertEqual(
            restore_formulas(protected, mapping),
            source
        )

    def test_display_formula(self):
        source = r"Equation: $$T=2\pi\sqrt{L/g}$$"

        protected, mapping = protect_formulas(source)

        self.assertEqual(len(mapping), 1)

        self.assertEqual(
            restore_formulas(protected, mapping),
            source
        )

    def test_missing_placeholder(self):
        _, mapping = protect_formulas(r"$F=ma$")

        with self.assertRaises(ValueError):
            restore_formulas("Missing formula", mapping)

    def test_duplicate_placeholder(self):
        protected, mapping = protect_formulas(r"$F=ma$")

        with self.assertRaises(ValueError):
            restore_formulas(
                protected + protected,
                mapping
            )

    def test_no_formula(self):
        source = "Select your answer"

        protected, mapping = protect_formulas(source)

        self.assertEqual(protected, source)
        self.assertEqual(mapping, {})


if __name__ == "__main__":
    unittest.main()
