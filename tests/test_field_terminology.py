import unittest

from skills.inquiry.localization.terminology import (
    get_term,
    get_terminology_instruction,
)


class FieldTerminologyTests(unittest.TestCase):

    def test_slovak_electric_field(self):
        self.assertEqual(
            get_term("Electric field strength", "sk"),
            "Intenzita elektrického poľa"
        )

    def test_ukrainian_electric_field(self):
        self.assertEqual(
            get_term("Electric field strength", "uk"),
            "Напруженість електричного поля"
        )

    def test_magnetic_quantities(self):
        for lang in ("sk", "uk", "ru"):
            self.assertNotEqual(
                get_term("Magnetic flux density", lang),
                get_term("Magnetic field strength", lang)
            )

    def test_resistance_and_resistivity(self):
        for lang in ("sk", "uk", "ru"):
            self.assertNotEqual(
                get_term("Electrical resistance", lang),
                get_term("Resistivity", lang)
            )

    def test_slovak_emf(self):
        self.assertEqual(
            get_term("Electromotive force", "sk"),
            "Elektromotorické napätie"
        )

    def test_ukrainian_emf(self):
        self.assertEqual(
            get_term("Electromotive force", "uk"),
            "Електрорушійна сила"
        )

    def test_context_rules(self):
        self.assertIn(
            "Distinguish magnetic flux density B",
            get_terminology_instruction("sk")
        )


if __name__ == "__main__":
    unittest.main()
