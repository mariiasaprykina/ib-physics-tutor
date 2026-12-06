import unittest

from io import BytesIO
from unittest.mock import patch

import streamlit as st

from docx import Document

from skills.instruments.pendulum_lab.document_export import (
    build_blank_protocol
)

from skills.instruments.pendulum_lab.document_localization import (
    document_answer
)


class PendulumDocumentLocaleTests(unittest.TestCase):

    def test_protocol_languages(self):

        titles = {
            "en": "Laboratory Protocol",
            "sk": "Laboratórny protokol",
            "uk": "Лабораторний протокол",
            "ru": "Лабораторный протокол"
        }

        for language, title in titles.items():

            with self.subTest(language=language):

                with patch.object(
                    st,
                    "session_state",
                    {"ui_language": language}
                ):

                    result = build_blank_protocol()

                    doc = Document(BytesIO(result))

                    text = "\n".join(
                        cell.text
                        for table in doc.tables
                        for row in table.rows
                        for cell in row.cells
                    )

                    self.assertIn(title, text)

                    self.assertIn("L (m)", text)

    def test_student_answer_preserved(self):

        answer = "T = 2*pi*sqrt(L/g)"

        for language in ("en", "sk", "uk", "ru"):

            with patch.object(
                st,
                "session_state",
                {"ui_language": language}
            ):

                self.assertEqual(
                    document_answer(answer),
                    answer
                )


if __name__ == "__main__":
    unittest.main()
