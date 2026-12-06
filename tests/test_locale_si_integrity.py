import unittest

from scripts.audit_si_notation import audit_language


class LocaleSIIntegrityTests(unittest.TestCase):

    def check_language(self, language):

        issues = audit_language(language)

        details = "\n".join(
            f"{item['found']} -> {item['expected']}: "
            f"{item['key'][:100]}"
            for item in issues
        )

        self.assertEqual(
            len(issues),
            0,
            details
        )

    def test_slovak(self):
        self.check_language("sk")

    def test_ukrainian(self):
        self.check_language("uk")

    def test_russian(self):
        self.check_language("ru")


if __name__ == "__main__":
    unittest.main()
