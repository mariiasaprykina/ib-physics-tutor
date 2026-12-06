import unittest
from unittest.mock import patch

from skills.translations import skill_text


class MathematicsLocalizationTests(unittest.TestCase):

    def translate(self, text, language, **values):

        with patch(
            "skills.translations.st.session_state",
            {"ui_language": language}
        ):
            return skill_text(text, **values)

    def test_english(self):
        self.assertEqual(
            self.translate("Gradient", "en"),
            "Gradient"
        )

    def test_slovak(self):
        self.assertEqual(
            self.translate("Gradient", "sk"),
            "Smernica"
        )

    def test_ukrainian(self):
        self.assertEqual(
            self.translate("Gradient", "uk"),
            "Кутовий коефіцієнт"
        )

    def test_russian(self):
        self.assertEqual(
            self.translate("Gradient", "ru"),
            "Угловой коэффициент"
        )

    def test_fallback(self):
        self.assertEqual(
            self.translate("Unknown interface label", "sk"),
            "Unknown interface label"
        )

    def test_dynamic_translation(self):
        self.assertEqual(
            self.translate(
                "Stage {current} of {total}",
                "sk",
                current=2,
                total=7
            ),
            "Krok 2 z 7"
        )


if __name__ == "__main__":
    unittest.main()
