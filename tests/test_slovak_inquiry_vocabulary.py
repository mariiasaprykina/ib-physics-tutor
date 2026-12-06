import json
import unittest
from pathlib import Path


class TestSlovakInquiryVocabulary(unittest.TestCase):

    def setUp(self):

        self.locale = json.loads(
            Path("skills/locales/sk.json")
            .read_text(encoding="utf-8")
        )

    def test_no_incorrect_investigation_terms(self):

        problems = []

        for key, value in self.locale.items():

            if not isinstance(value, str):
                continue

            if (
                "vyšetrova" in value.casefold()
                or "vyšetruj" in value.casefold()
            ):

                problems.append((key, value))

        self.assertEqual(problems, [])

    def test_guided_investigation(self):

        self.assertEqual(
            self.locale["Guided investigation"],
            "Riadené bádanie"
        )

    def test_independent_investigation(self):

        self.assertEqual(
            self.locale["Independent investigation"],
            "Samostatné bádanie"
        )


if __name__ == "__main__":
    unittest.main()
