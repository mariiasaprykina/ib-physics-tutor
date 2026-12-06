import re

import plotly.graph_objects as go

from skills.translations import skill_text


def localize_graph_text(text):

    if not isinstance(text, str) or not text:
        return text

    translated = skill_text(text)

    if translated != text:
        return translated

    match = re.fullmatch(
        r"Residual \((.+)\)",
        text
    )

    if match:

        unit = match.group(1)

        return f"{skill_text('Residual')} ({unit})"

    return text


def localize_figure(figure):

    result = go.Figure(figure)

    if result.layout.title.text:

        result.layout.title.text = localize_graph_text(
            result.layout.title.text
        )

    for trace in result.data:

        if trace.name:

            trace.name = localize_graph_text(
                trace.name
            )

    for axis in (
        result.layout.xaxis,
        result.layout.yaxis
    ):

        if axis.title.text:

            axis.title.text = localize_graph_text(
                axis.title.text
            )

    return result
