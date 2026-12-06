import json
import unittest

from unittest.mock import patch, Mock

from skills.inquiry.localization.ai_context import (
    get_ai_terminology_context,
    get_contextual_terminology,
)

from skills.inquiry.localization.translator import (
    translate_batch,
)

from skills.inquiry.localization.terminology_groups import (
    TERM_GROUPS,
)


class TestPedagogicalIntegration(unittest.TestCase):

    def test_scientific_inquiry_group(self):

        self.assertIn(
            "scientific_inquiry",
            TERM_GROUPS
        )

        self.assertIn(
            "Research question",
            TERM_GROUPS["scientific_inquiry"]
        )

    def test_slovak_context(self):

        result = get_contextual_terminology(
            "sk",
            question="How do I plan an experiment?"
        )

        self.assertIn("riadené bádanie", result)
        self.assertIn("samostatné bádanie", result)

    def test_explicit_slovak_language(self):

        with patch(
            "streamlit.session_state",
            {
                "ai_language": "sk",
                "ui_language": "en",
                "keep_english_terms": False
            }
        ):

            result = get_ai_terminology_context(
                question="How do I formulate a hypothesis?"
            )

        self.assertIn("riadené bádanie", result)
        self.assertIn("výskumná otázka", result)

    def test_automatic_language(self):

        with patch(
            "streamlit.session_state",
            {
                "ai_language": "auto",
                "ui_language": "sk",
                "keep_english_terms": True
            }
        ):

            result = get_ai_terminology_context(
                question="How do I plan an investigation?"
            )

        self.assertIn("riadené bádanie", result)
        self.assertIn("кероване дослідження", result)
        self.assertIn(
            "исследование под руководством",
            result
        )

    def test_english_context(self):

        result = get_contextual_terminology(
            "en",
            question="Scientific inquiry"
        )

        self.assertEqual(result, "")

    def test_translation_engine(self):

        client = Mock()

        client.responses.create.return_value = Mock(
            status="completed",
            output_text=json.dumps({
                "t0": "Riadené bádanie"
            })
        )

        result = translate_batch(
            client,
            ["Guided investigation"],
            "Slovak"
        )

        instructions = (
            client.responses.create
            .call_args.kwargs["instructions"]
        )

        self.assertIn(
            "riadené bádanie",
            instructions
        )

        self.assertEqual(
            result["Guided investigation"],
            "Riadené bádanie"
        )


if __name__ == "__main__":
    unittest.main()
