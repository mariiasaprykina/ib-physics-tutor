from .math_labels import format_plot_axis

from dataclasses import dataclass
from typing import Optional
import math

import plotly.graph_objects as go

from .dataset import ExperimentalDataset, Variable
from .regression import LinearRegressionResult


@dataclass(frozen=True)
class PlotLine:

    slope: float
    intercept: float
    label: str

    color: str = "#2563eb"
    dash: str = "solid"


def axis_label(variable: Variable) -> str:

    return format_plot_axis(variable)


def get_plot_range(dataset):

    if not dataset.measurements:
        raise ValueError("Dataset is empty.")

    lower = min(
        m.x - (m.dx or 0)
        for m in dataset.measurements
    )

    upper = max(
        m.x + (m.dx or 0)
        for m in dataset.measurements
    )

    span = upper - lower

    padding = (
        span * 0.08
        if span > 0
        else max(abs(lower) * 0.08, 0.1)
    )

    return lower - padding, upper + padding


def add_plot_line(
    fig,
    line: PlotLine,
    x_min: float,
    x_max: float
):

    fig.add_trace(
        go.Scatter(
            x=[x_min, x_max],
            y=[
                line.slope * x_min + line.intercept,
                line.slope * x_max + line.intercept
            ],
            mode="lines",
            name=line.label,
            line=dict(
                color=line.color,
                width=2,
                dash=line.dash
            ),
            hoverinfo="skip"
        )
    )


def create_experimental_plot(
    dataset: ExperimentalDataset,
    lines: Optional[list[PlotLine]] = None,
    show_error_bars: bool = True,
    show_uncertainty_rectangles: bool = False,
    show_origin: bool = False
):

    if not dataset.measurements:
        raise ValueError("Dataset is empty.")

    fig = go.Figure()

    x = dataset.get_x()
    y = dataset.get_y()

    dx = dataset.get_dx()
    dy = dataset.get_dy()

    error_x = None
    error_y = None

    if show_error_bars:

        if any(v is not None for v in dx):

            error_x = dict(
                type="data",
                array=dx,
                visible=True,
                thickness=1.3,
                width=4
            )

        if any(v is not None for v in dy):

            error_y = dict(
                type="data",
                array=dy,
                visible=True,
                thickness=1.3,
                width=4
            )

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers",
            name="Experimental measurements",
            marker=dict(
                size=8,
                color="#172554"
            ),
            error_x=error_x,
            error_y=error_y,
            hovertemplate=(
                f"{dataset.x_variable.symbol}"
                " = %{x:.5g}<br>"
                f"{dataset.y_variable.symbol}"
                " = %{y:.5g}"
                "<extra></extra>"
            )
        )
    )

    if show_uncertainty_rectangles:

        for m in dataset.measurements:

            if m.dx is None or m.dy is None:
                continue

            fig.add_shape(
                type="rect",
                x0=m.x - m.dx,
                x1=m.x + m.dx,
                y0=m.y - m.dy,
                y1=m.y + m.dy,
                fillcolor="rgba(37,99,235,0.10)",
                line=dict(
                    color="rgba(37,99,235,0.4)",
                    width=1
                ),
                layer="below"
            )

    x_min, x_max = get_plot_range(dataset)

    if show_origin:
        x_min = min(x_min, 0)
        x_max = max(x_max, 0)

    for line in lines or []:

        add_plot_line(
            fig,
            line,
            x_min,
            x_max
        )

    fig.update_layout(
        title=dataset.title,
        template="plotly_white",
        height=520,
        margin=dict(
            l=65,
            r=25,
            t=65,
            b=65
        ),
        hovermode="closest",
        dragmode="zoom",
        legend=dict(
            orientation="h",
            y=-0.22
        )
    )

    fig.update_xaxes(
        title_text=axis_label(dataset.x_variable),
        range=[x_min, x_max],
        showgrid=True,
        gridcolor="#e5e7eb",
        zeroline=True,
        showline=True,
        ticks="outside"
    )

    fig.update_yaxes(
        title_text=axis_label(dataset.y_variable),
        showgrid=True,
        gridcolor="#e5e7eb",
        zeroline=True,
        showline=True,
        ticks="outside",
        rangemode="tozero" if show_origin else "normal"
    )

    return fig


def create_residual_plot(
    dataset: ExperimentalDataset,
    regression: LinearRegressionResult
):

    if len(dataset) != regression.sample_size:
        raise ValueError(
            "Regression and dataset sizes differ."
        )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=dataset.get_x(),
            y=list(regression.residuals),
            mode="markers",
            name="Residuals",
            marker=dict(
                size=8,
                color="#2563eb"
            )
        )
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#64748b"
    )

    fig.update_layout(
        title="Residual plot",
        template="plotly_white",
        height=320,
        xaxis_title=axis_label(
            dataset.x_variable
        ),
        yaxis_title=(
            f"Residual ({dataset.y_variable.unit})"
            if dataset.y_variable.unit
            else "Residual"
        )
    )

    return fig
