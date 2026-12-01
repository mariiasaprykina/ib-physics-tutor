import unittest
from unittest.mock import patch

from skills.inquiry.tutor.student_profile import (
    build_student_profile
)


def attempt(
    question_id,
    number=1,
    correct=True,
    hint=False,
    activity="practice",
    session="session-1",
    version="1.0"
):
    return {
        "activity_type": activity,
        "question_id": question_id,
        "session_id": session,
        "content_version": version,
        "attempt_number": number,
        "is_correct": correct,
        "hint_used": hint
    }


class TestStudentProfile(unittest.TestCase):

    def check_profile(self, rows, completed, independent):

        with patch(
            "skills.inquiry.tutor.student_profile.get_skill_attempts",
            return_value=rows
        ):
            profile = build_student_profile("test_skill")

        self.assertEqual(
            profile["completed_tasks"], completed
        )

        self.assertEqual(
            profile["independent_successes"], independent
        )

    def test_empty_history(self):
        self.check_profile([], 0, 0)

    def test_independent_success(self):
        self.check_profile(
            [attempt("q1")], 1, 1
        )

    def test_success_with_hint(self):
        self.check_profile(
            [attempt("q1", hint=True)], 1, 0
        )

    def test_success_after_error(self):
        self.check_profile(
            [
                attempt("q1", 1, False),
                attempt("q1", 2, True)
            ],
            1, 0
        )

    def test_unsolved_task(self):
        self.check_profile(
            [attempt("q1", correct=False)], 0, 0
        )

    def test_multiple_questions(self):
        self.check_profile(
            [
                attempt("q1"),
                attempt("q2"),
                attempt("q3", hint=True)
            ],
            3, 2
        )

    def test_ignore_assessment(self):
        self.check_profile(
            [attempt("q1", activity="assessment")],
            0, 0
        )

    def test_learn_mode(self):
        self.check_profile(
            [attempt("q1", activity="learn")],
            1, 1
        )

    def test_unsorted_attempts(self):
        self.check_profile(
            [
                attempt("q1", 2, True),
                attempt("q1", 1, False)
            ],
            1, 0
        )

    def test_duplicate_success(self):
        self.check_profile(
            [
                attempt("q1", 1),
                attempt("q1", 2)
            ],
            1, 1
        )


if __name__ == "__main__":
    unittest.main()
