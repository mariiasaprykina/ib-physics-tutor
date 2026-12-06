import unittest

from unittest.mock import patch, Mock

import streamlit as st

from translations import sync_language_setting


class LanguageStateTests(unittest.TestCase):

    def test_interface_language(self):

        state = {
            "ui_language": "en",
            "_ui_language_widget": "sk"
        }

        with patch.object(st, "session_state", state):

            sync_language_setting(
                "ui_language",
                "_ui_language_widget"
            )

        self.assertEqual(state["ui_language"], "sk")

    def test_ai_language(self):

        state = {
            "ai_language": "auto",
            "_ai_language_widget": "uk"
        }

        with patch.object(st, "session_state", state):

            sync_language_setting(
                "ai_language",
                "_ai_language_widget"
            )

        self.assertEqual(state["ai_language"], "uk")

    def test_english_terms(self):

        state = {
            "keep_english_terms": True,
            "_keep_english_terms_widget": False
        }

        with patch.object(st, "session_state", state):

            sync_language_setting(
                "keep_english_terms",
                "_keep_english_terms_widget"
            )

        self.assertFalse(state["keep_english_terms"])

    def test_callback(self):

        callback = Mock()

        state = {
            "ui_language": "en",
            "_ui_language_widget": "ru"
        }

        with patch.object(st, "session_state", state):

            sync_language_setting(
                "ui_language",
                "_ui_language_widget",
                callback
            )

        callback.assert_called_once()

    def test_widget_cleanup(self):

        state = {
            "ui_language": "en",
            "_ui_language_widget": "sk"
        }

        with patch.object(st, "session_state", state):

            sync_language_setting(
                "ui_language",
                "_ui_language_widget"
            )

            del state["_ui_language_widget"]

            self.assertEqual(
                state["ui_language"], "sk"
            )


if __name__ == "__main__":
    unittest.main()
