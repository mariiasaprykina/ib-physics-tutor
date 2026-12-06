import unittest
from unittest.mock import patch, Mock

from skills.mathematics.adaptive_support import (
    get_mathematics_support,
    record_mathematics_event,
)

MODULE = "skills.mathematics.adaptive_support"


class MathematicsSupportTests(unittest.TestCase):

    def test_guest_support(self):

        with patch(f"{MODULE}.st.session_state", {}):
            result = get_mathematics_support(0)

        self.assertEqual(result["level"], 2)
        self.assertFalse(result["personalised"])


    def test_authenticated_support(self):

        with (
            patch(
                f"{MODULE}.st.session_state",
                {"user_id": "test-user"}
            ),
            patch(
                f"{MODULE}.prepare_adaptive_support",
                return_value={"support_level": 3}
            ),
            patch(
                f"{MODULE}.get_support_state",
                return_value=Mock(
                    level=3,
                    reason="Additional support"
                )
            )
        ):

            result = get_mathematics_support(0)

        self.assertEqual(result["level"], 3)
        self.assertTrue(result["personalised"])


    def test_expired_authentication(self):

        session = {"user_id": "test-user"}

        def expire_session(*args, **kwargs):
            session.clear()
            return {"support_level": 2}

        with (
            patch(
                f"{MODULE}.st.session_state",
                session
            ),
            patch(
                f"{MODULE}.prepare_adaptive_support",
                side_effect=expire_session
            ),
            patch(
                f"{MODULE}.get_support_state"
            ) as get_state
        ):

            result = get_mathematics_support(0)

            get_state.assert_not_called()

        self.assertFalse(result["personalised"])
        self.assertEqual(result["level"], 2)


    def test_guest_event_not_saved(self):

        with (
            patch(f"{MODULE}.st.session_state", {}),
            patch(
                f"{MODULE}.register_learning_event"
            ) as register
        ):

            result = record_mathematics_event(
                session_id="test",
                task_id="LIN-P01",
                stage=0,
                attempt_number=1,
                is_correct=True
            )

            register.assert_not_called()

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
