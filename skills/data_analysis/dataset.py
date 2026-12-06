from dataclasses import dataclass
from typing import Optional
import math


@dataclass(frozen=True)
class Measurement:

    x: float
    y: float

    dx: Optional[float] = None
    dy: Optional[float] = None

    def __post_init__(self):

        for value in (self.x, self.y):
            if not math.isfinite(value):
                raise ValueError(
                    "Measurements must be finite."
                )

        for value in (self.dx, self.dy):
            if value is not None:
                if not math.isfinite(value) or value < 0:
                    raise ValueError(
                        "Uncertainty must be finite "
                        "and non-negative."
                    )


@dataclass(frozen=True)
class Variable:

    name: str
    symbol: str
    unit: str


@dataclass
class ExperimentalDataset:

    title: str
    x_variable: Variable
    y_variable: Variable
    measurements: list[Measurement]

    def add_measurement(
        self,
        x: float,
        y: float,
        dx: Optional[float] = None,
        dy: Optional[float] = None
    ):

        self.measurements.append(
            Measurement(x, y, dx, dy)
        )

    def remove_measurement(self, index: int):

        self.measurements.pop(index)

    def get_x(self):

        return [m.x for m in self.measurements]

    def get_y(self):

        return [m.y for m in self.measurements]

    def get_dx(self):

        return [m.dx for m in self.measurements]

    def get_dy(self):

        return [m.dy for m in self.measurements]

    def to_records(self):

        return [
            {
                "x": m.x,
                "y": m.y,
                "dx": m.dx,
                "dy": m.dy
            }
            for m in self.measurements
        ]

    def __len__(self):

        return len(self.measurements)
