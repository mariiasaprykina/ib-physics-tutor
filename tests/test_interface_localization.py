import unittest
from unittest.mock import patch, MagicMock

from skills.translations import skill_text

from skills.mathematics.support_panel import (
    render_mathematics_support,
)

from skills.mathematics.assessment.feedback_renderer import (
    render_recommendations,
)


LANGUAGES = ("en", "sk", "uk", "ru")


class TestInterfaceLocalization(unittest.TestCase):

    def test_recommended_review(self):

        expected = {
            "en": "Recommended review",
            "sk": "Odporúčané opakovanie",
            "uk": "Рекомендоване повторення",
            "ru": "Рекомендуемое повторение"
        }

        for lang in LANGUAGES:

            with self.subTest(language=lang):

                with patch(
                    "skills.translations.st.session_state",
                    {"ui_language": lang}
                ), patch(
                    "skills.mathematics.support_panel.st.markdown"
                ) as markdown, patch(
                    "skills.mathematics.support_panel.st.write"
                ), patch(
                    "skills.mathematics.support_panel.st.caption"
                ), patch(
                    "skills.mathematics.support_panel.st.container",
                    return_value=MagicMock()
                ), patch(
                    "skills.mathematics.support_panel.render_support_indicator"
                ), patch(
                    "skills.mathematics.support_panel.get_mathematics_support",
                    return_value={
                        "level": 3,
                        "personalised": True,
                        "prerequisites": [
                            {
                                "skill_id": "I1.05",
                                "title": "Independent variables"
                            },
                            {
                                "skill_id": "I1.06",
                                "title": "Dependent variables"
                            }
                        ]
                    }
                ):

                    render_mathematics_support(0)

                    markdown.assert_any_call(
                        "#### " + expected[lang]
                    )

                    markdown.assert_any_call(
                        "**I1.05** — "
                        + skill_text("Independent variables")
                    )

                    markdown.assert_any_call(
                        "**I1.06** — "
                        + skill_text("Dependent variables")
                    )

    def test_assessment_feedback(self):

        for lang in LANGUAGES:

            with self.subTest(language=lang):

                with patch(
                    "skills.translations.st.session_state",
                    {"ui_language": lang}
                ), patch(
                    "skills.mathematics.assessment.feedback_renderer.st.divider"
                ), patch(
                    "skills.mathematics.assessment.feedback_renderer.st.subheader"
                ) as subheader, patch(
                    "skills.mathematics.assessment.feedback_renderer.st.markdown"
                ) as markdown, patch(
                    "skills.mathematics.assessment.feedback_renderer.st.caption"
                ) as caption, patch(
                    "skills.mathematics.assessment.feedback_renderer.st.warning"
                ), patch(
                    "skills.mathematics.assessment.feedback_renderer.st.write"
                ) as write, patch(
                    "skills.mathematics.assessment.feedback_renderer.st.container",
                    return_value=MagicMock()
                ), patch(
                    "skills.mathematics.assessment.feedback_renderer.get_recommendations",
                    return_value=[
                        {
                            "competency": "variables",
                            "score": 0,
                            "maximum": 2,
                            "priority": "high",
                            "message": (
                                "Review independent and dependent variables."
                            ),
                            "skills": ["I1.05", "I1.06"]
                        }
                    ]
                ):

                    render_recommendations({})

                    subheader.assert_called_with(
                        skill_text("Your next learning steps")
                    )

                    markdown.assert_called_with(
                        "**"
                        + skill_text("Experimental variables")
                        + "**"
                    )

                    write.assert_called_with(
                        skill_text(
                            "Review independent and dependent variables."
                        )
                    )

                    caption.assert_any_call(
                        skill_text(
                            "Score: {score}/{maximum}",
                            score=0,
                            maximum=2
                        )
                    )

                    caption.assert_any_call(
                        skill_text("Recommended skills:")
                        + " I1.05, I1.06"
                    )


if __name__ == "__main__":
    unittest.main()
