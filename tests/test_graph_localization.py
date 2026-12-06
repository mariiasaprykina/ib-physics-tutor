import unittest

from unittest.mock import patch

import streamlit as st
import plotly.graph_objects as go

from skills.data_analysis.graph_localization import (
    localize_figure
)


class GraphLocalizationTests(unittest.TestCase):

    def create_graph(self):

        fig = go.Figure()

        fig.add_scatter(
            x=[1, 2, 3],
            y=[2, 4, 6],
            name="Experimental measurements"
        )

        fig.update_layout(
            title="Residual plot",
            xaxis_title="L (m)",
            yaxis_title="Residual (s)"
        )

        return fig

    def translate(self, figure, language):

        with patch.object(
            st,
            "session_state",
            {"ui_language": language}
        ):

            return localize_figure(figure)

    def test_slovak(self):

        fig = self.translate(
            self.create_graph(), "sk"
        )

        self.assertEqual(
            fig.layout.title.text,
            "Graf rezíduí"
        )

    def test_ukrainian(self):

        fig = self.translate(
            self.create_graph(), "uk"
        )

        self.assertEqual(
            fig.data[0].name,
            "Експериментальні вимірювання"
        )

    def test_russian(self):

        fig = self.translate(
            self.create_graph(), "ru"
        )

        self.assertEqual(
            fig.layout.yaxis.title.text,
            "Остаток (s)"
        )

    def test_english(self):

        fig = self.translate(
            self.create_graph(), "en"
        )

        self.assertEqual(
            fig.layout.title.text,
            "Residual plot"
        )

    def test_data_preserved(self):

        original = self.create_graph()

        translated = self.translate(
            original, "sk"
        )

        self.assertEqual(
            list(original.data[0].x),
            list(translated.data[0].x)
        )

        self.assertEqual(
            list(original.data[0].y),
            list(translated.data[0].y)
        )

    def test_original_not_modified(self):

        original = self.create_graph()

        self.translate(original, "uk")

        self.assertEqual(
            original.layout.title.text,
            "Residual plot"
        )

    def test_si_axis_preserved(self):

        translated = self.translate(
            self.create_graph(), "ru"
        )

        self.assertEqual(
            translated.layout.xaxis.title.text,
            "L (m)"
        )


if __name__ == "__main__":
    unittest.main()
