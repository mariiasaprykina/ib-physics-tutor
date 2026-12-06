from dataclasses import dataclass
import math
import statistics

from skills.data_analysis.dataset import (
    Variable,
    ExperimentalDataset
)


@dataclass(frozen=True)
class PendulumMeasurement:

    length: float
    length_uncertainty: float

    initial_angle: float
    mass: float
    gravity: float

    oscillations: int
    measured_time: float
    time_uncertainty: float

    def __post_init__(self):

        values = (
            self.length,
            self.length_uncertainty,
            self.initial_angle,
            self.mass,
            self.gravity,
            self.measured_time,
            self.time_uncertainty
        )

        if not all(
            math.isfinite(v) for v in values
        ):
            raise ValueError(
                "Measurements must be finite."
            )

        if self.length <= 0:
            raise ValueError("Invalid length.")

        if self.mass <= 0 or self.gravity <= 0:
            raise ValueError("Invalid parameters.")

        if not 0 < self.initial_angle < 180:
            raise ValueError("Invalid amplitude.")

        if self.measured_time <= 0:
            raise ValueError("Invalid time.")

        if (
            not isinstance(self.oscillations, int)
            or self.oscillations < 1
        ):
            raise ValueError(
                "Invalid number of oscillations."
            )

        if (
            self.length_uncertainty < 0
            or self.time_uncertainty < 0
        ):
            raise ValueError(
                "Uncertainties must be non-negative."
            )

    @property
    def period(self):

        return (
            self.measured_time
            / self.oscillations
        )

    @property
    def period_uncertainty(self):

        return (
            self.time_uncertainty
            / self.oscillations
        )


def summarize_repeated_measurements(
    measurements
):

    measurements = list(measurements)

    if not measurements:
        raise ValueError("No measurements.")

    first = measurements[0]

    for item in measurements:

        if (
            item.length != first.length
            or item.initial_angle != first.initial_angle
            or item.mass != first.mass
            or item.gravity != first.gravity
        ):
            raise ValueError(
                "Experimental conditions differ."
            )

    periods = [
        item.period
        for item in measurements
    ]

    mean_period = statistics.mean(periods)

    half_range = (
        (max(periods) - min(periods)) / 2
    )

    instrument_uncertainty = max(
        item.period_uncertainty
        for item in measurements
    )

    return {
        "length": first.length,
        "length_uncertainty": max(
            item.length_uncertainty
            for item in measurements
        ),
        "mean_period": mean_period,
        "half_range": half_range,
        "instrument_uncertainty": (
            instrument_uncertainty
        ),
        "period_uncertainty": max(
            half_range,
            instrument_uncertainty
        ),
        "repetitions": len(measurements)
    }


def create_length_period_dataset(
    measurements
):

    measurements = list(measurements)

    if not measurements:
        raise ValueError("No measurements.")

    first = measurements[0]

    groups = {}

    for item in measurements:

        if (
            item.initial_angle != first.initial_angle
            or item.mass != first.mass
            or item.gravity != first.gravity
        ):
            raise ValueError(
                "Controlled variables changed."
            )

        groups.setdefault(
            item.length, []
        ).append(item)

    dataset = ExperimentalDataset(
        title="Pendulum: length and period",
        x_variable=Variable(
            "Length", "L", "m"
        ),
        y_variable=Variable(
            "Period", "T", "s"
        ),
        measurements=[]
    )

    for length in sorted(groups):

        summary = summarize_repeated_measurements(
            groups[length]
        )

        dataset.add_measurement(
            length,
            summary["mean_period"],
            summary["length_uncertainty"],
            summary["period_uncertainty"]
        )

    return dataset
