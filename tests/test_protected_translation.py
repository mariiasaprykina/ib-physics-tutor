import json
import unittest

from unittest.mock import Mock
from types import SimpleNamespace

from skills.inquiry.localization.translator import (
    translate_batch
)


class ProtectedTranslationTests(unittest.TestCase):

    def make_client(self, translations):
        client = Mock()

        client.responses.create.return_value = (
            SimpleNamespace(
                status="completed",
                output_text=json.dumps(translations)
            )
        )

        return client

    def test_latex_translation(self):

        original = r"Calculate $F=ma$."

        client = self.make_client({
            "t0": "Vypočítaj __PHYSICS_FORMULA_0__."
        })

        result = translate_batch(
            client,
            [original],
            "Slovak"
        )

        self.assertEqual(
            result[original],
            r"Vypočítaj $F=ma$."
        )

        request = client.responses.create.call_args.kwargs
        payload = json.loads(request["input"])

        self.assertEqual(
            payload["t0"],
            "Calculate __PHYSICS_FORMULA_0__."
        )

    def test_multiple_formulas(self):

        original = r"From $0.1\,\mathrm{N}$ to $0.3\,\mathrm{N}$."

        client = self.make_client({
            "t0": (
                "Od __PHYSICS_FORMULA_0__ "
                "do __PHYSICS_FORMULA_1__."
            )
        })

        result = translate_batch(
            client,
            [original],
            "Slovak"
        )

        self.assertEqual(
            result[original],
            r"Od $0.1\,\mathrm{N}$ do $0.3\,\mathrm{N}$."
        )

    def test_plain_equation(self):

        original = "Compare with Y = mX + c."

        client = self.make_client({
            "t0": "Porovnaj s __PHYSICS_FORMULA_0__."
        })

        result = translate_batch(
            client,
            [original],
            "Slovak"
        )

        self.assertEqual(
            result[original],
            "Porovnaj s Y = mX + c."
        )

    def test_dynamic_placeholder(self):

        original = "Question {current} of {total}"

        client = self.make_client({
            "t0": (
                "Otázka __PHYSICS_FORMULA_0__ "
                "z __PHYSICS_FORMULA_1__"
            )
        })

        result = translate_batch(
            client,
            [original],
            "Slovak"
        )

        self.assertEqual(
            result[original],
            "Otázka {current} z {total}"
        )

    def test_reject_missing_formula(self):

        client = self.make_client({
            "t0": "Vypočítaj silu."
        })

        with self.assertRaises(ValueError):
            translate_batch(
                client,
                [r"Calculate $F=ma$."],
                "Slovak"
            )

    def test_reject_duplicate_formula(self):

        client = self.make_client({
            "t0": (
                "__PHYSICS_FORMULA_0__ "
                "__PHYSICS_FORMULA_0__"
            )
        })

        with self.assertRaises(ValueError):
            translate_batch(
                client,
                [r"Calculate $F=ma$."],
                "Slovak"
            )

    def test_multiple_strings(self):

        client = self.make_client({
            "t0": "Vypočítaj __PHYSICS_FORMULA_0__.",
            "t1": "Urči __PHYSICS_FORMULA_0__."
        })

        result = translate_batch(
            client,
            ["Calculate $F=ma$.", "Find $v=s/t$."],
            "Slovak"
        )

        self.assertEqual(
            result["Calculate $F=ma$."],
            "Vypočítaj $F=ma$."
        )

        self.assertEqual(
            result["Find $v=s/t$."],
            "Urči $v=s/t$."
        )


if __name__ == "__main__":
    unittest.main()
