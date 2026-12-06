import unittest
from unittest.mock import patch

from translations import (
    LANGUAGES,
    TRANSLATIONS,
    t,
)


class NavigationLocalizationTests(unittest.TestCase):

    def test_all_languages(self):

        keys = (
            "practice",
            "exam",
            "diagnostic",
            "progress",
            "question_bank",
            "skill",
            "virtual_laboratories",
            "graph_analysis",
        )

        for language in LANGUAGES:

            for key in keys:

                with self.subTest(
                    language=language,
                    key=key
                ):

                    self.assertIn(
                        key,
                        TRANSLATIONS[language]
                    )

                    self.assertTrue(
                        TRANSLATIONS[language][key].strip()
                    )

    def test_slovak_navigation(self):

        with patch(
            "translations.st.session_state",
            {"ui_language": "sk"}
        ):

            self.assertEqual(
                t("question_bank"),
                "Banka úloh"
            )

            self.assertEqual(
                t("skill"),
                "Zručnosti"
            )

            self.assertEqual(
                t("virtual_laboratories"),
                "Virtuálne laboratóriá"
            )

            self.assertEqual(
                t("graph_analysis"),
                "Analýza grafov"
            )

    def test_ukrainian_navigation(self):

        with patch(
            "translations.st.session_state",
            {"ui_language": "uk"}
        ):

            self.assertEqual(
                t("question_bank"),
                "Банк завдань"
            )

    def test_english_fallback(self):

        with patch(
            "translations.st.session_state",
            {"ui_language": "unknown"}
        ):

            self.assertEqual(
                t("graph_analysis"),
                "Graph Analysis"
            )


if __name__ == "__main__":
    unittest.main()
