import unittest

from skills.inquiry.localization.terminology import (
    get_term,
    get_terminology_instruction,
)


class NuclearTerminologyTests(unittest.TestCase):

    def test_slovak_atomic_number(self):
        self.assertEqual(
            get_term("Atomic number", "sk"),
            "Protónové číslo"
        )

    def test_slovak_mass_number(self):
        self.assertEqual(
            get_term("Mass number", "sk"),
            "Nukleónové číslo"
        )

    def test_ukrainian_mass_defect(self):
        self.assertEqual(
            get_term("Mass defect", "uk"),
            "Дефект маси"
        )

    def test_slovak_work_function(self):
        self.assertEqual(
            get_term("Work function", "sk"),
            "Výstupná práca"
        )

    def test_ukrainian_work_function(self):
        self.assertEqual(
            get_term("Work function", "uk"),
            "Робота виходу"
        )

    def test_fusion_and_fission(self):
        for lang in ("sk", "uk", "ru"):
            self.assertNotEqual(
                get_term("Nuclear fusion", lang),
                get_term("Nuclear fission", lang)
            )

    def test_quantum_instruction(self):
        self.assertIn(
            "Photoelectric effect = Fotoelektrický jav",
            get_terminology_instruction("sk")
        )


if __name__ == "__main__":
    unittest.main()
