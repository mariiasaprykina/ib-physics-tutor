import unittest

from skills.inquiry.localization.si_notation import (
    normalize_si_unit,
    preserve_si_units
)


class SINotationTests(unittest.TestCase):

    def test_all_basic_units(self):

        cases = {
            "м": "m",
            "с": "s",
            "кг": "kg",
            "А": "A",
            "Н": "N",
            "Дж": "J",
            "Вт": "W",
            "Па": "Pa",
            "Гц": "Hz",
            "Кл": "C",
            "Ом": "Ω",
            "Бк": "Bq"
        }

        for original, expected in cases.items():

            with self.subTest(unit=original):

                self.assertEqual(
                    normalize_si_unit(original),
                    expected
                )

    def test_acceleration(self):
        self.assertEqual(
            preserve_si_units("g (м/с²)"),
            "g (m/s²)"
        )

    def test_multiple_units(self):
        self.assertEqual(
            preserve_si_units("L (м), t (с), m (кг)"),
            "L (m), t (s), m (kg)"
        )

    def test_existing_si(self):
        self.assertEqual(
            preserve_si_units("F (N), E (J)"),
            "F (N), E (J)"
        )

    def test_normal_text(self):
        self.assertEqual(
            preserve_si_units("Hypothesis (optional)"),
            "Hypothesis (optional)"
        )

    def test_formula_preserved(self):
        self.assertEqual(
            preserve_si_units("T = 2*pi*sqrt(L/g)"),
            "T = 2*pi*sqrt(L/g)"
        )


if __name__ == "__main__":
    unittest.main()
