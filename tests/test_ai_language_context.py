import unittest
from unittest.mock import patch

from skills.inquiry.localization.ai_context import (
    get_ai_terminology_context
)


class AILanguageContextTests(unittest.TestCase):

    def context(self, **settings):

        with patch(
            "skills.inquiry.localization.ai_context.st.session_state",
            settings
        ):
            return get_ai_terminology_context()

    def test_slovak_terminology(self):

        result = self.context(ai_language="sk")

        self.assertIn("Smernica", result)

    def test_ukrainian_terminology(self):

        result = self.context(ai_language="uk")

        self.assertIn("Кутовий коефіцієнт", result)

    def test_russian_terminology(self):

        result = self.context(ai_language="ru")

        self.assertIn("Угловой коэффициент", result)

    def test_auto_language(self):

        result = self.context(
            ai_language="auto",
            ui_language="sk"
        )

        self.assertIn(
            "Fallback language code: sk",
            result
        )

    def test_english_terms_enabled(self):

        result = self.context(
            ai_language="sk",
            keep_english_terms=True
        )

        self.assertIn(
            "original English IB Physics",
            result
        )

    def test_english_terms_disabled(self):

        result = self.context(
            ai_language="sk",
            keep_english_terms=False
        )

        self.assertIn(
            "Do not routinely duplicate",
            result
        )

    def test_preserve_formulas(self):

        result = self.context(ai_language="uk")

        self.assertIn("LaTeX", result)
        self.assertIn("SI units", result)


if __name__ == "__main__":
    unittest.main()
