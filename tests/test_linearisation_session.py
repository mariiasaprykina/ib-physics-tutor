import unittest

from unittest.mock import patch

from skills.mathematics.assessment.session_service import (
    initialise_assessment_session,
    finalise_assessment_session
)

MODULE = "skills.mathematics.assessment.session_service"


class TestLinearisationSession(unittest.TestCase):

    @patch(MODULE + ".start_linearisation_session")
    def test_single_session(self, start):

        start.return_value = "test-session"

        state = {}
        task = {"id": "LIN-A01"}

        initialise_assessment_session(state, task, "SL")
        initialise_assessment_session(state, task, "SL")

        start.assert_called_once()

    @patch(MODULE + ".save_linearisation_result")
    def test_single_save(self, save):

        state = {
            "database_session_id": "test-session",
            "answers": {}
        }

        task = {"id": "LIN-A01"}

        self.assertTrue(
            finalise_assessment_session(state, task, {})
        )

        self.assertTrue(
            finalise_assessment_session(state, task, {})
        )

        save.assert_called_once()

    @patch(MODULE + ".save_linearisation_result")
    def test_retry_after_error(self, save):

        save.side_effect = [
            RuntimeError("Connection error"),
            "test-session"
        ]

        state = {
            "database_session_id": "test-session",
            "answers": {}
        }

        task = {"id": "LIN-A01"}

        self.assertFalse(
            finalise_assessment_session(state, task, {})
        )

        self.assertFalse(state.get("result_saved", False))

        self.assertTrue(
            finalise_assessment_session(state, task, {})
        )

        self.assertTrue(state["result_saved"])

        self.assertEqual(save.call_count, 2)

    def test_missing_session(self):

        state = {"answers": {}}

        self.assertFalse(
            finalise_assessment_session(state, {}, {})
        )


if __name__ == "__main__":
    unittest.main()
