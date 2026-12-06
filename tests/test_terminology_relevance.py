import unittest

from skills.inquiry.localization.terminology_retrieval import (
    retrieve_terms,
    retrieve_related_terms,
)


class TerminologyRelevanceTests(unittest.TestCase):

    def test_circular_motion(self):

        terms = retrieve_related_terms(
            "Explain centripetal force"
        )

        self.assertIn("Centripetal force", terms)
        self.assertIn("Angular velocity", terms)

        self.assertNotIn("Nuclear force", terms)
        self.assertNotIn("Electromotive force", terms)
        self.assertNotIn("Lorentz force", terms)

    def test_photoelectric_effect(self):

        terms = retrieve_related_terms(
            "Explain the photoelectric effect"
        )

        self.assertIn("Photoelectric effect", terms)
        self.assertIn("Work function", terms)

        self.assertNotIn("Doppler effect", terms)

    def test_measurement_uncertainty(self):

        terms = retrieve_related_terms(
            "What is measurement uncertainty?"
        )

        self.assertIn("Measurement uncertainty", terms)
        self.assertIn("Absolute uncertainty", terms)

        self.assertNotIn("Uncertainty principle", terms)

    def test_plural(self):

        self.assertIn(
            "Standing wave",
            retrieve_terms("Explain standing waves")
        )

    def test_ukrainian(self):

        terms = retrieve_related_terms(
            "Що таке доцентрова сила?"
        )

        self.assertIn("Centripetal force", terms)
        self.assertNotIn("Nuclear force", terms)

    def test_slovak(self):

        terms = retrieve_related_terms(
            "Čo je dostredivá sila?"
        )

        self.assertIn("Centripetal force", terms)
        self.assertNotIn("Nuclear force", terms)


if __name__ == "__main__":
    unittest.main()
