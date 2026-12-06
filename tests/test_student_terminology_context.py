import unittest

from skills.inquiry.localization.student_context import (
    extract_student_question,
    extract_physics_topic,
    build_terminology_query
)


class StudentTerminologyContextTests(unittest.TestCase):

    def test_latest_question(self):

        messages = [
            {"role": "user", "content": "Explain velocity"},
            {"role": "assistant", "content": "Velocity is..."},
            {"role": "user", "content": "Explain centripetal force"}
        ]

        self.assertEqual(
            extract_student_question(messages),
            "Explain centripetal force"
        )

    def test_ignore_assistant(self):

        messages = [
            {"role": "user", "content": "Explain acceleration"},
            {"role": "assistant", "content": "Example answer"}
        ]

        self.assertEqual(
            extract_student_question(messages),
            "Explain acceleration"
        )

    def test_empty_messages(self):

        self.assertEqual(
            extract_student_question([]),
            ""
        )

    def test_topic(self):

        context = {
            "topic": "Circular motion",
            "title": "Centripetal force"
        }

        result = extract_physics_topic(context)

        self.assertIn("Circular motion", result)
        self.assertIn("Centripetal force", result)

    def test_student_draft(self):

        result = build_terminology_query(
            {},
            [],
            "The force increases with speed"
        )

        self.assertIn(
            "The force increases with speed",
            result["question"]
        )

    def test_combined_context(self):

        result = build_terminology_query(
            {"topic": "Circular motion"},
            [
                {
                    "role": "user",
                    "content": "Explain this"
                }
            ]
        )

        self.assertEqual(
            result["question"],
            "Explain this"
        )

        self.assertEqual(
            result["topic"],
            "Circular motion"
        )


if __name__ == "__main__":
    unittest.main()
