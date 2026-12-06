import unittest

from scripts.fix_si_notation import fix_translation


class FixSINotationTests(unittest.TestCase):

    def test_length(self):

        self.assertEqual(
            fix_translation(
                "Length (m)",
                "Длина (м)"
            ),
            "Длина (m)"
        )

    def test_millimetres(self):

        self.assertEqual(
            fix_translation(
                "Extension (mm)",
                "Подовження (мм)"
            ),
            "Подовження (mm)"
        )

    def test_multiple_units(self):

        self.assertEqual(
            fix_translation(
                "Length (m), Period (s)",
                "Довжина (м), Період (с)"
            ),
            "Довжина (m), Період (s)"
        )

    def test_unrelated_text(self):

        self.assertEqual(
            fix_translation(
                "Example (optional)",
                "Пример (с)"
            ),
            "Пример (с)"
        )

    def test_correct_translation(self):

        self.assertEqual(
            fix_translation(
                "Force (N)",
                "Sila (N)"
            ),
            "Sila (N)"
        )

    def test_idempotence(self):

        original = "Mass (kg)"
        translated = "Маса (кг)"

        corrected = fix_translation(
            original,
            translated
        )

        self.assertEqual(
            fix_translation(original, corrected),
            corrected
        )


if __name__ == "__main__":
    unittest.main()
