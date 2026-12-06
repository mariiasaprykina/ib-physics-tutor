import unittest

from unittest.mock import patch

from skills.instruments.pendulum_lab import (
    document_localization as module
)


class DocumentSIUnitsTests(unittest.TestCase):

    def test_length(self):
        self.assertEqual(
            module.preserve_si_units("L (м)"),
            "L (m)"
        )

    def test_time(self):
        self.assertEqual(
            module.preserve_si_units("Час (с)"),
            "Час (s)"
        )

    def test_mass(self):
        self.assertEqual(
            module.preserve_si_units("Масса (кг)"),
            "Масса (kg)"
        )

    def test_acceleration(self):
        self.assertEqual(
            module.preserve_si_units("g (м/с²)"),
            "g (m/s²)"
        )

    def test_protected_symbol(self):

        with patch.object(
            module,
            "skill_text",
            return_value="L (м)"
        ):

            self.assertEqual(
                module.document_text("L (m)"),
                "L (m)"
            )

    def test_normal_text_preserved(self):
        self.assertEqual(
            module.preserve_si_units(
                "Hypothesis (optional)"
            ),
            "Hypothesis (optional)"
        )

    def test_student_answer_unchanged(self):
        self.assertEqual(
            module.document_answer("Длина (м)"),
            "Длина (м)"
        )


if __name__ == "__main__":
    unittest.main()
