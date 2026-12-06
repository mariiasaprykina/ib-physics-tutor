import unittest

from skills.inquiry.localization.pedagogical_terminology import (
    get_pedagogical_instruction,
)


class TestPedagogicalTerminology(unittest.TestCase):

    def test_slovak_guided_inquiry(self):

        instruction = get_pedagogical_instruction("sk")

        self.assertIn("riadené bádanie", instruction)

    def test_slovak_independent_inquiry(self):

        instruction = get_pedagogical_instruction("sk")

        self.assertIn("samostatné bádanie", instruction)

    def test_slovak_context_distinction(self):

        instruction = get_pedagogical_instruction("sk")

        for term in ("bádanie", "skúmanie", "výskum"):
            self.assertIn(term, instruction)

    def test_ukrainian_terminology(self):

        instruction = get_pedagogical_instruction("uk")

        self.assertIn(
            "дослідницьке питання",
            instruction
        )

    def test_russian_terminology(self):

        instruction = get_pedagogical_instruction("ru")

        self.assertIn(
            "исследовательский вопрос",
            instruction
        )

    def test_english_requires_no_translation(self):

        self.assertEqual(
            get_pedagogical_instruction("en"),
            ""
        )


if __name__ == "__main__":
    unittest.main()
