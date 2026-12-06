from dataclasses import dataclass
import math

from scipy.special import ellipk, ellipj


@dataclass(frozen=True)
class PendulumParameters:

    length: float = 0.6
    gravity: float = 9.81
    initial_angle: float = 10.0
    mass: float = 0.1

    def __post_init__(self):

        values = (
            self.length,
            self.gravity,
            self.initial_angle,
            self.mass
        )

        if not all(
            math.isfinite(v) for v in values
        ):
            raise ValueError(
                "Parameters must be finite."
            )

        if self.length <= 0:
            raise ValueError(
                "Length must be positive."
            )

        if self.gravity <= 0:
            raise ValueError(
                "Gravity must be positive."
            )

        if self.mass <= 0:
            raise ValueError(
                "Mass must be positive."
            )

        if not 0 <= self.initial_angle < 180:
            raise ValueError(
                "Invalid initial angle."
            )


def small_angle_period(
    parameters: PendulumParameters
) -> float:

    return 2 * math.pi * math.sqrt(
        parameters.length / parameters.gravity
    )


def exact_period(
    parameters: PendulumParameters
) -> float:

    theta = math.radians(
        parameters.initial_angle
    )

    m = math.sin(theta / 2) ** 2

    return float(
        4
        * math.sqrt(
            parameters.length
            / parameters.gravity
        )
        * ellipk(m)
    )


def angular_position(
    parameters: PendulumParameters,
    time: float
) -> float:

    if not math.isfinite(time) or time < 0:
        raise ValueError(
            "Time must be finite and non-negative."
        )

    theta0 = math.radians(
        parameters.initial_angle
    )

    k = math.sin(theta0 / 2)
    m = k ** 2

    omega = math.sqrt(
        parameters.gravity
        / parameters.length
    )

    phase = (
        ellipk(m) - omega * time
    )

    sn, _, _, _ = ellipj(phase, m)

    value = max(
        -1.0,
        min(1.0, k * sn)
    )

    return 2 * math.asin(value)


def pendulum_position(
    parameters: PendulumParameters,
    time: float
):

    theta = angular_position(
        parameters, time
    )

    return {
        "x": parameters.length * math.sin(theta),
        "y": -parameters.length * math.cos(theta),
        "angle": theta
    }


def oscillation_duration(
    parameters: PendulumParameters,
    oscillations: int
) -> float:

    if (
        not isinstance(oscillations, int)
        or oscillations < 1
    ):
        raise ValueError(
            "Oscillations must be a positive integer."
        )

    if parameters.initial_angle == 0:
        raise ValueError(
            "A pendulum at rest does not oscillate."
        )

    return (
        exact_period(parameters)
        * oscillations
    )


def approximation_error(
    parameters: PendulumParameters
) -> float:

    exact = exact_period(parameters)
    approximate = small_angle_period(parameters)

    return (
        abs(exact - approximate)
        / exact
        * 100
    )
