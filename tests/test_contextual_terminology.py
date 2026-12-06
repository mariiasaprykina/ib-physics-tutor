import unittest
from unittest.mock import patch

from skills.inquiry.localization.ai_context import (
    get_contextual_terminology,
    get_ai_terminology_context,
)


class ContextualTerminologyTests(unittest.TestCase):

    def test_slovak_context(self):

        result = get_contextual_terminology(
            "sk",
            "Explain centripetal force"
        )

        self.assertIn("Dostredivá sila", result)
        self.assertNotIn("Nuclear force =", result)

    def test_ukrainian_context(self):

        result = get_contextual_terminology(
            "uk",
            "Explain centripetal force"
        )

        self.assertIn("Доцентрова сила", result)

    def test_russian_context(self):

        result = get_contextual_terminology(
            "ru",
            "Explain centripetal force"
        )

        self.assertIn("Центростремительная сила", result)

    def test_english_context(self):

        self.assertEqual(
            get_contextual_terminology(
                "en",
                "Explain centripetal force"
            ),
            ""
        )

    def test_fallback(self):

        result = get_contextual_terminology(
            "sk",
            "xyzabc"
        )

        self.assertIn("Dostredivá sila", result)
        self.assertIn("Fotoelektrický jav", result)

    def test_topic_context(self):

        result = get_contextual_terminology(
            "sk",
            question="Explain this",
            topic="Centripetal force"
        )

        self.assertIn("Dostredivá sila", result)

    def test_explicit_language(self):

        with patch(
            "skills.inquiry.localization.ai_context.st.session_state",
            {
                "ai_language": "uk",
                "ui_language": "sk",
                "keep_english_terms": True
            }
        ):

            result = get_ai_terminology_context(
                "Explain centripetal force"
            )

        self.assertIn("Доцентрова сила", result)
        self.assertNotIn("Dostredivá sila", result)

    def test_automatic_language(self):

        with patch(
            "skills.inquiry.localization.ai_context.st.session_state",
            {
                "ai_language": "auto",
                "ui_language": "sk",
                "keep_english_terms": True
            }
        ):

            result = get_ai_terminology_context(
                "Explain centripetal force"
            )

        self.assertIn("Dostredivá sila", result)
        self.assertIn("Доцентрова сила", result)
        self.assertIn("Центростремительная сила", result)


if __name__ == "__main__":
    unittest.main()
