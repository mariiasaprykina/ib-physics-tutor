import unittest

from skills.inquiry.tutor.adaptive import (
    determine_support,
    get_support_instruction,
    SupportProfile
)


class TestAdaptiveScaffolding(unittest.TestCase):

    def test_new_student(self):
        result = determine_support()
        self.assertEqual(result.level, 2)
        self.assertEqual(result.reason, "default_support")

    def test_independent_student(self):
        result = determine_support(
            completed_tasks=5,
            independent_successes=4
        )
        self.assertEqual(result.level, 1)

    def test_insufficient_history(self):
        result = determine_support(
            completed_tasks=2,
            independent_successes=2
        )
        self.assertEqual(result.level, 2)

    def test_one_failed_attempt(self):
        result = determine_support(
            unsuccessful_attempts=1
        )
        self.assertEqual(result.level, 2)

    def test_two_failed_attempts(self):
        result = determine_support(
            unsuccessful_attempts=2
        )
        self.assertEqual(result.level, 3)

    def test_three_failed_attempts(self):
        result = determine_support(
            unsuccessful_attempts=3
        )
        self.assertEqual(result.level, 4)

    def test_repeated_difficulty(self):
        result = determine_support(
            repeated_difficulty=True
        )
        self.assertEqual(result.level, 4)

    def test_structure_requested(self):
        result = determine_support(
            requested_action="structure"
        )
        self.assertEqual(result.level, 3)

    def test_concept_requested(self):
        result = determine_support(
            requested_action="concept"
        )
        self.assertEqual(result.level, 2)

    def test_example_requested(self):
        result = determine_support(
            requested_action="example"
        )
        self.assertEqual(result.level, 2)

    def test_difficulty_priority(self):
        result = determine_support(
            completed_tasks=10,
            independent_successes=10,
            unsuccessful_attempts=3
        )
        self.assertEqual(result.level, 4)

    def test_support_instructions(self):
        for level in range(1, 5):
            with self.subTest(level=level):
                profile = SupportProfile(
                    level=level,
                    reason="test"
                )
                instruction = get_support_instruction(profile)

                self.assertIn(
                    f"Adaptive support level: {level}",
                    instruction
                )


if __name__ == "__main__":
    unittest.main()
