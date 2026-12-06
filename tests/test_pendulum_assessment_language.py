import unittest
from unittest.mock import patch

from skills.instruments.pendulum_lab import (
    assessment_language as module
)


class AssessmentLanguageTests(unittest.TestCase):

    def test_explicit_languages(self):

        for code, name in module.LANGUAGE_NAMES.items():

            with self.subTest(language=code):

                with patch.object(
                    module.st,
                    "session_state",
                    {
                        "ai_language": code,
                        "ui_language": "en"
                    }
                ):

                    self.assertEqual(
                        module.get_assessment_language(),
                        code
                    )

                    instruction = (
                        module.get_assessment_language_instruction()
                    )

                    self.assertIn(name, instruction)

    def test_auto_language(self):

        with patch.object(
            module.st,
            "session_state",
            {
                "ai_language": "auto",
                "ui_language": "uk"
            }
        ):

            self.assertEqual(
                module.get_assessment_language(),
                "uk"
            )

    def test_default_language(self):

        with patch.object(
            module.st,
            "session_state",
            {}
        ):

            self.assertEqual(
                module.get_assessment_language(),
                "en"
            )

    def test_unsupported_language(self):

        with patch.object(
            module.st,
            "session_state",
            {"ai_language": "unknown"}
        ):

            self.assertEqual(
                module.get_assessment_language(),
                "en"
            )

    def test_scientific_assessment_policy(self):

        with patch.object(
            module.st,
            "session_state",
            {"ai_language": "sk"}
        ):

            instruction = (
                module.get_assessment_language_instruction()
            )

            self.assertIn(
                "same scientific assessment criteria",
                instruction
            )

            self.assertIn(
                "section identifiers",
                instruction
            )

            self.assertIn(
                "SI units",
                instruction
            )


if __name__ == "__main__":
    unittest.main()
