import json
import unittest

from unittest.mock import patch, MagicMock

from skills.inquiry.tutor.engine import get_tutor_response


class TutorTerminologyIntegrationTests(unittest.TestCase):

    def run_tutor(self, language, question):

        context = {
            "mode": "learn",
            "topic": "Circular motion",
            "title": "Centripetal force",
            "_adaptive_instruction": "Provide guiding hints."
        }

        messages = [
            {
                "role": "user",
                "content": question
            }
        ]

        state = {
            "ai_language": language,
            "ui_language": language,
            "keep_english_terms": True
        }

        with (
            patch.dict(
                "os.environ",
                {"OPENAI_API_KEY": "test-key"}
            ),
            patch(
                "skills.inquiry.tutor.engine.OpenAI"
            ) as mock_openai,
            patch(
                "skills.inquiry.localization.ai_context.st.session_state",
                state
            ),
            patch(
                "skills.inquiry.tutor.engine.get_language_instruction",
                return_value="Language instruction"
            )
        ):

            response = MagicMock()
            response.status = "completed"
            response.output_text = "Test tutor response"

            client = mock_openai.return_value
            client.responses.create.return_value = response

            answer = get_tutor_response(
                "T3.27",
                context,
                messages
            )

            self.assertEqual(
                answer,
                "Test tutor response"
            )

            client.responses.create.assert_called_once()

            return client.responses.create.call_args.kwargs

    def test_slovak_terminology(self):

        request = self.run_tutor(
            "sk",
            "Explain centripetal force"
        )

        instructions = request["instructions"]

        self.assertIn(
            "Centripetal force = Dostredivá sila",
            instructions
        )

        self.assertNotIn(
            "Nuclear force =",
            instructions
        )

    def test_ukrainian_terminology(self):

        request = self.run_tutor(
            "uk",
            "Що таке доцентрова сила?"
        )

        self.assertIn(
            "Centripetal force = Доцентрова сила",
            request["instructions"]
        )

    def test_russian_terminology(self):

        request = self.run_tutor(
            "ru",
            "Объясни центростремительную силу"
        )

        self.assertIn(
            "Centripetal force = Центростремительная сила",
            request["instructions"]
        )

    def test_english_language(self):

        request = self.run_tutor(
            "en",
            "Explain centripetal force"
        )

        self.assertNotIn(
            "Dostredivá sila",
            request["instructions"]
        )

    def test_adaptive_instruction_preserved(self):

        request = self.run_tutor(
            "sk",
            "Explain centripetal force"
        )

        self.assertIn(
            "Provide guiding hints.",
            request["instructions"]
        )

    def test_student_question_preserved(self):

        question = "Ako závisí sila od rýchlosti?"

        request = self.run_tutor("sk", question)

        payload = json.loads(request["input"])

        self.assertEqual(
            payload["conversation"][-1]["content"],
            question
        )

    def test_storage_disabled(self):

        request = self.run_tutor(
            "sk",
            "Explain centripetal force"
        )

        self.assertFalse(request["store"])


if __name__ == "__main__":
    unittest.main()
