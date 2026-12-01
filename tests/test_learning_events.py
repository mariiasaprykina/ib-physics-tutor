import unittest
from unittest.mock import patch

from skills.inquiry.tutor.learning_events import (
    record_quick_check_result
)

from skills.inquiry.tutor.support_state import (
    get_support_state,
    get_support_history
)


class TestLearningEvents(unittest.TestCase):

    def setUp(self):

        self.session = {"user_id": "test_student"}

        self.state_patch = patch(
            "skills.inquiry.tutor.support_state.st.session_state",
            self.session
        )

        self.profile_patch = patch(
            "skills.inquiry.tutor.learning_events.prepare_adaptive_support",
            return_value={"support_level": 2}
        )

        self.state_patch.start()
        self.profile_patch.start()

        self.addCleanup(self.state_patch.stop)
        self.addCleanup(self.profile_patch.stop)

    def submit(
        self,
        question,
        correct=True,
        hint=False,
        attempt=1,
        skill="I1.1"
    ):

        return record_quick_check_result(
            skill_id=skill,
            question_id=question,
            session_id="test_session",
            attempt_number=attempt,
            is_correct=correct,
            hint_used=hint
        )

    def test_wrong_answer(self):

        result = self.submit("q1", correct=False)

        self.assertEqual(result.level, 3)

    def test_repeated_errors(self):

        self.submit("q1", correct=False)

        result = self.submit(
            "q1",
            correct=False,
            attempt=2
        )

        self.assertEqual(result.level, 4)

    def test_independent_successes(self):

        self.submit("q1")
        result = self.submit("q2")

        self.assertEqual(result.level, 1)

    def test_hint_does_not_reduce_support(self):

        self.submit("q1", hint=True)
        result = self.submit("q2", hint=True)

        self.assertEqual(result.level, 2)

    def test_duplicate_event(self):

        self.submit("q1", correct=False)
        result = self.submit("q1", correct=False)

        self.assertEqual(result.level, 3)

        history = get_support_history("I1.1")

        self.assertEqual(len(history), 1)

    def test_skill_isolation(self):

        self.submit("q1", correct=False)

        other = get_support_state("I1.2")

        self.assertEqual(other.level, 2)

    def test_user_isolation(self):

        self.submit("q1", correct=False)

        self.session["user_id"] = "another_student"

        result = get_support_state("I1.1")

        self.assertEqual(result.level, 2)

    def test_unsupported_skill(self):

        result = self.submit(
            "q1",
            skill="A1"
        )

        self.assertIsNone(result)

    def test_support_history(self):

        self.submit("q1", correct=False)

        history = get_support_history("I1.1")

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["previous_level"], 2)
        self.assertEqual(history[0]["current_level"], 3)
        self.assertEqual(history[0]["event"], "difficulty")

    def test_complete_learning_cycle(self):

        self.submit("q1", correct=False)
        self.submit("q2", correct=False)

        self.assertEqual(
            get_support_state("I1.1").level,
            4
        )

        for number in range(3, 9):
            self.submit(f"q{number}")

        self.assertEqual(
            get_support_state("I1.1").level,
            1
        )


if __name__ == "__main__":
    unittest.main()
