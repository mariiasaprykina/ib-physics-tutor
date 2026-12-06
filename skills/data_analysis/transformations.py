import math
from enum import Enum
from typing import Optional

from .dataset import (
    Variable,
    Measurement,
    ExperimentalDataset
)


class Transformation(str, Enum):

    IDENTITY = "identity"
    SQUARE = "square"
    CUBE = "cube"
    SQRT = "sqrt"
    RECIPROCAL = "reciprocal"
    INVERSE_SQUARE = "inverse_square"
    LN = "ln"
    LOG10 = "log10"


def transform_value(
    value: float,
    transformation: Transformation,
    reference: float = 1.0
) -> float:

    t = Transformation(transformation)

    if t == Transformation.IDENTITY:
        return value

    if t == Transformation.SQUARE:
        return value ** 2

    if t == Transformation.CUBE:
        return value ** 3

    if t == Transformation.SQRT:
        if value < 0:
            raise ValueError(
                "Square root requires x >= 0."
            )
        return math.sqrt(value)

    if t == Transformation.RECIPROCAL:
        if value == 0:
            raise ValueError(
                "Cannot divide by zero."
            )
        return 1 / value

    if t == Transformation.INVERSE_SQUARE:
        if value == 0:
            raise ValueError(
                "Cannot divide by zero."
            )
        return 1 / value ** 2

    if t in (
        Transformation.LN,
        Transformation.LOG10
    ):
        if value <= 0 or reference <= 0:
            raise ValueError(
                "Logarithm requires positive values."
            )

        if t == Transformation.LN:
            return math.log(value / reference)

        return math.log10(value / reference)

    raise ValueError("Unknown transformation.")


def transform_uncertainty(
    value: float,
    uncertainty: Optional[float],
    transformation: Transformation
) -> Optional[float]:

    if uncertainty is None:
        return None

    t = Transformation(transformation)

    if t == Transformation.IDENTITY:
        return uncertainty

    if t == Transformation.SQUARE:
        return 2 * abs(value) * uncertainty

    if t == Transformation.CUBE:
        return 3 * value ** 2 * uncertainty

    if t == Transformation.SQRT:
        if value <= 0:
            raise ValueError(
                "Undefined uncertainty at x <= 0."
            )

        if value - uncertainty < 0:
            raise ValueError(
                "Uncertainty interval crosses domain."
            )

        return uncertainty / (
            2 * math.sqrt(value)
        )

    if t in (
        Transformation.RECIPROCAL,
        Transformation.INVERSE_SQUARE
    ):
        if abs(value) <= uncertainty:
            raise ValueError(
                "Uncertainty interval includes zero."
            )

        if t == Transformation.RECIPROCAL:
            return uncertainty / value ** 2

        return (
            2 * uncertainty / abs(value) ** 3
        )

    if t in (
        Transformation.LN,
        Transformation.LOG10
    ):
        if value <= uncertainty:
            raise ValueError(
                "Logarithm interval must be positive."
            )

        if t == Transformation.LN:
            return uncertainty / value

        return uncertainty / (
            value * math.log(10)
        )

    raise ValueError("Unknown transformation.")


def transform_variable(
    variable: Variable,
    transformation: Transformation,
    reference: float = 1.0
) -> Variable:

    t = Transformation(transformation)

    if t == Transformation.IDENTITY:
        return variable

    symbol = variable.symbol
    unit = variable.unit

    simple_symbol = (
        symbol if symbol.isalnum()
        else f"({symbol})"
    )

    simple_unit = (
        unit if unit.isalnum()
        else f"({unit})"
    )

    mapping = {
        Transformation.SQUARE: (
            f"{simple_symbol}²",
            f"{simple_unit}²"
        ),
        Transformation.CUBE: (
            f"{simple_symbol}³",
            f"{simple_unit}³"
        ),
        Transformation.SQRT: (
            f"√({symbol})",
            f"({unit})^0.5"
        ),
        Transformation.RECIPROCAL: (
            f"1/({symbol})",
            f"({unit})⁻¹"
        ),
        Transformation.INVERSE_SQUARE: (
            f"1/({symbol})²",
            f"({unit})⁻²"
        ),
        Transformation.LN: (
            f"ln({symbol}/{reference:g} {unit})",
            ""
        ),
        Transformation.LOG10: (
            f"log₁₀({symbol}/{reference:g} {unit})",
            ""
        )
    }

    new_symbol, new_unit = mapping[t]

    return Variable(
        name=f"{t.value} of {variable.name}",
        symbol=new_symbol,
        unit=new_unit
    )


def transform_dataset(
    dataset: ExperimentalDataset,
    x_transform: Transformation = Transformation.IDENTITY,
    y_transform: Transformation = Transformation.IDENTITY,
    x_reference: float = 1.0,
    y_reference: float = 1.0
) -> ExperimentalDataset:

    measurements = []

    for m in dataset.measurements:

        measurements.append(
            Measurement(
                x=transform_value(
                    m.x, x_transform, x_reference
                ),
                y=transform_value(
                    m.y, y_transform, y_reference
                ),
                dx=transform_uncertainty(
                    m.x, m.dx, x_transform
                ),
                dy=transform_uncertainty(
                    m.y, m.dy, y_transform
                )
            )
        )

    return ExperimentalDataset(
        title=f"{dataset.title} - transformed",
        x_variable=transform_variable(
            dataset.x_variable,
            x_transform,
            x_reference
        ),
        y_variable=transform_variable(
            dataset.y_variable,
            y_transform,
            y_reference
        ),
        measurements=measurements
    )
