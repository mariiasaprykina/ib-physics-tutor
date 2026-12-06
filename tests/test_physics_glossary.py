import unittest

from skills.inquiry.localization.terminology import (
    TERMINOLOGY,
    get_term,
    get_terminology_instruction,
)


class PhysicsGlossaryTests(unittest.TestCase):

    def test_slovak_centripetal_force(self):

        self.assertEqual(
            get_term("Centripetal force", "sk"),
            "Dostredivá sila"
        )

    def test_ukrainian_centripetal_force(self):

        self.assertEqual(
            get_term("Centripetal force", "uk"),
            "Доцентрова сила"
        )

    def test_russian_centripetal_force(self):

        self.assertEqual(
            get_term("Centripetal force", "ru"),
            "Центростремительная сила"
        )

    def test_all_languages_available(self):

        for term, translations in TERMINOLOGY.items():

            for lang in ("sk", "uk", "ru"):

                self.assertIn(lang, translations)
                self.assertTrue(translations[lang].strip())

    def test_unknown_term(self):

        self.assertEqual(
            get_term("Unknown term", "sk"),
            "Unknown term"
        )

    def test_slovak_instruction(self):

        self.assertIn(
            "Centripetal force = Dostredivá sila",
            get_terminology_instruction("sk")
        )

    def test_ukrainian_instruction(self):

        self.assertIn(
            "Centripetal force = Доцентрова сила",
            get_terminology_instruction("uk")
        )

    def test_english_instruction(self):

        self.assertEqual(
            get_terminology_instruction("en"),
            ""
        )


if __name__ == "__main__":
    unittest.main()
