import unittest

from skills.physics_topics import (
    TOPIC_TRANSLATIONS,
    get_topic_name,
    get_topic_label,
)


class PhysicsTopicsTests(unittest.TestCase):

    def test_topic_count(self):
        self.assertEqual(len(TOPIC_TRANSLATIONS), 29)

    def test_english(self):
        self.assertEqual(
            get_topic_name("A.1", "en"),
            "Kinematics"
        )

    def test_slovak(self):
        self.assertEqual(
            get_topic_name("A.1", "sk"),
            "Kinematika"
        )

    def test_ukrainian(self):
        self.assertEqual(
            get_topic_name("A.1", "uk"),
            "Кінематика"
        )

    def test_russian(self):
        self.assertEqual(
            get_topic_name("A.1", "ru"),
            "Кинематика"
        )

    def test_unknown_topic(self):
        self.assertEqual(
            get_topic_name("UNKNOWN", "sk"),
            "UNKNOWN"
        )

    def test_preserve_topic_code(self):
        self.assertEqual(
            get_topic_label("A.1", "sk"),
            "A.1 — Kinematika"
        )

    def test_all_topics(self):
        for code in TOPIC_TRANSLATIONS:
            for language in ("en", "sk", "uk", "ru"):
                self.assertTrue(
                    get_topic_name(code, language)
                )


if __name__ == "__main__":
    unittest.main()
