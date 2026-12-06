import base64

import plotly.io as pio

from .graph_localization import localize_figure


def serialize_graph(figure):

    return figure.to_json()


def restore_graph(serialized):

    return pio.from_json(serialized)


def export_graph_png(figure):

    figure = localize_figure(figure)

    return figure.to_image(
        format="png",
        width=1200,
        height=800,
        scale=2
    )


def encode_graph_png(figure):

    return base64.b64encode(
        export_graph_png(figure)
    ).decode("ascii")


def decode_graph_png(encoded):

    return base64.b64decode(encoded)
