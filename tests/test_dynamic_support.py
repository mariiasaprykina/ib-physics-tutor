import unittest

from skills.inquiry.tutor.dynamic_support import (
    DynamicSupport,
    update_support
)


class TestDynamicSupport(unittest.TestCase):

    def test_initial_state(self):
        state = DynamicSupport(level=2)
        self.assertEqual(state.level, 2)
        self.assertEqual(state.consecutive_successes, 0)

    def test_difficulty_increases_support(self):
        state = DynamicSupport(level=2)
        result = update_support(state, "difficulty")
        self.assertEqual(result.level, 3)

    def test_repeated_difficulty(self):
        state = DynamicSupport(level=2)
        state = update_support(state, "difficulty")
        state = update_support(state, "difficulty")
        self.assertEqual(state.level, 4)
        self.assertEqual(state.consecutive_difficulties, 2)

    def test_maximum_support(self):
        state = DynamicSupport(level=4)
        result = update_support(state, "difficulty")
        self.assertEqual(result.level, 4)

    def test_single_success(self):
        state = DynamicSupport(level=3)
        result = update_support(state, "success")
        self.assertEqual(result.level, 3)
        self.assertEqual(result.consecutive_successes, 1)

    def test_two_successes_reduce_support(self):
        state = DynamicSupport(level=3)
        state = update_support(state, "success")
        state = update_support(state, "success")
        self.assertEqual(state.level, 2)

    def test_gradual_fading(self):
        state = DynamicSupport(level=4)

        for _ in range(6):
            state = update_support(state, "success")

        self.assertEqual(state.level, 1)

    def test_minimum_support(self):
        state = DynamicSupport(level=1)

        for _ in range(10):
            state = update_support(state, "success")

        self.assertEqual(state.level, 1)

    def test_difficulty_resets_successes(self):
        state = DynamicSupport(
            level=2,
            consecutive_successes=1
        )
        result = update_support(state, "difficulty")
        self.assertEqual(result.consecutive_successes, 0)
        self.assertEqual(result.level, 3)

    def test_request_more_help(self):
        state = DynamicSupport(level=1)
        result = update_support(
            state, "request_more_help"
        )
        self.assertEqual(result.level, 2)

    def test_neutral_event(self):
        state = DynamicSupport(level=3)
        result = update_support(state, "neutral")
        self.assertEqual(result, state)

    def test_invalid_event(self):
        with self.assertRaises(ValueError):
            update_support(
                DynamicSupport(level=2),
                "unknown"
            )

    def test_invalid_level(self):
        with self.assertRaises(ValueError):
            update_support(
                DynamicSupport(level=5),
                "success"
            )


if __name__ == "__main__":
    unittest.main()
