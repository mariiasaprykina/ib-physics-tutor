import unittest

from skills.inquiry.localization.validation import (
    validate_translation
)


class TranslationValidationTests(unittest.TestCase):

    def test_valid_translation(self):
        self.assertEqual(
            validate_translation(
                "Independent variable",
                "Nezávislá premenná"
            ),
            []
        )

    def test_preserved_formula(self):
        self.assertEqual(
            validate_translation(
                r"Calculate $T^2$.",
                r"Vypočítajte $T^2$."
            ),
            []
        )

    def test_changed_formula(self):
        self.assertTrue(
            validate_translation(
                r"Calculate $T^2$.",
                r"Vypočítajte $T^3$."
            )
        )

    def test_missing_formula(self):
        self.assertTrue(
            validate_translation(
                r"Calculate $T^2$.",
                "Vypočítajte hodnotu."
            )
        )

    def test_preserved_placeholders(self):
        self.assertEqual(
            validate_translation(
                "Stage {current} of {total}",
                "Krok {current} z {total}"
            ),
            []
        )

    def test_missing_placeholder(self):
        self.assertTrue(
            validate_translation(
                "Stage {current} of {total}",
                "Krok {current}"
            )
        )

    def test_empty_translation(self):
        self.assertTrue(
            validate_translation("Gradient", "")
        )


if __name__ == "__main__":
    unittest.main()
