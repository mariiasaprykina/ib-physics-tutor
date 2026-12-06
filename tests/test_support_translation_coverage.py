import json
import unittest
from pathlib import Path

from skills.inquiry.tutor.support_indicator import LEVEL_NAMES

from skills.mathematics.assessment.feedback import (
    RECOMMENDATIONS,
)

from skills.mathematics.assessment.result_renderer import (
    COMPETENCY_LABELS,
)


KEYS = {
    "Recommended review",
    "Independent variables",
    "Dependent variables",
    "Review these prerequisite skills if you need additional support.",
    "Return to the original investigation after reviewing the relevant concept.",
    "Current support level",
    "Your next learning steps",
    "Recommended skills:",
    "Score: {score}/{maximum}",
    "High revision priority",
    "Support level",
    "Request number",
    "Number of requests",
    "Adaptive Learning Analytics",
    "Support trajectory",
    "Support level distribution",
}

KEYS.update(LEVEL_NAMES.values())
KEYS.update(COMPETENCY_LABELS.values())

KEYS.update(
    item["message"]
    for item in RECOMMENDATIONS.values()
)


class TestSupportTranslationCoverage(unittest.TestCase):

    def test_all_required_translations(self):

        for lang in ("en", "sk", "uk", "ru"):

            data = json.loads(
                Path(f"skills/locales/{lang}.json")
                .read_text(encoding="utf-8")
            )

            for key in sorted(KEYS):

                with self.subTest(language=lang, key=key):

                    self.assertIn(key, data)

                    value = data[key]

                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip())

                    if lang != "en":
                        self.assertNotEqual(value, key)

    def test_score_placeholders_preserved(self):

        for lang in ("en", "sk", "uk", "ru"):

            data = json.loads(
                Path(f"skills/locales/{lang}.json")
                .read_text(encoding="utf-8")
            )

            with self.subTest(language=lang):

                value = data["Score: {score}/{maximum}"]

                self.assertIn("{score}", value)
                self.assertIn("{maximum}", value)

                formatted = value.format(
                    score=1,
                    maximum=2
                )

                self.assertIn("1/2", formatted)


if __name__ == "__main__":
    unittest.main()
