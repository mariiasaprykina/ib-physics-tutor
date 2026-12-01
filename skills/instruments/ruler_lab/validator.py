import math


MODEL_VERSION = "1.0"
RULER_LENGTH = 150


def validate_observation(mode, parameters):

    if mode not in {
        "scale", "parallax", "uncertainty"
    }:
        raise ValueError("Invalid experiment mode")

    p = {}

    for key in [
        "x1", "x2", "h",
        "eyeX", "eyeHeight", "division"
    ]:

        value = parameters[key]

        if isinstance(value, bool):
            raise ValueError("Invalid parameter")

        value = float(value)

        if not math.isfinite(value):
            raise ValueError("Non-finite parameter")

        p[key] = value

    x1 = p["x1"]
    x2 = p["x2"]
    h = p["h"]
    eye_x = p["eyeX"]
    H = p["eyeHeight"]
    d = p["division"]

    if not 0 <= x1 < x2 <= RULER_LENGTH:
        raise ValueError("Invalid object position")

    if d not in {1, 2, 5, 10}:
        raise ValueError("Invalid scale division")

    if not 0 <= h <= 20:
        raise ValueError("Invalid object height")

    if not 60 <= H <= 200:
        raise ValueError("Invalid observer height")

    if not 0 <= eye_x <= 150:
        raise ValueError("Invalid observer position")

    if mode != "parallax":
        h = 0

    p["h"] = h

    apparent1 = x1 + h * (x1 - eye_x) / (H - h)

    apparent2 = x2 + h * (x2 - eye_x) / (H - h)

    if not (
        0 <= apparent1 <= apparent2 <= RULER_LENGTH
    ):
        raise ValueError(
            "Projected edge outside measuring scale"
        )

    # Equivalent to JavaScript Math.round
    reading1 = math.floor(apparent1 / d + 0.5) * d
    reading2 = math.floor(apparent2 / d + 0.5) * d

    true_length = x2 - x1
    apparent_length = apparent2 - apparent1
    measured_length = reading2 - reading1

    results = {
        "trueLength": true_length,
        "apparent1": apparent1,
        "apparent2": apparent2,
        "apparentLength": apparent_length,
        "reading1": reading1,
        "reading2": reading2,
        "measuredLength": measured_length,

        "angle1": math.degrees(
            math.atan2(x1 - eye_x, H - h)
        ),

        "angle2": math.degrees(
            math.atan2(x2 - eye_x, H - h)
        ),

        "parallax1": apparent1 - x1,
        "parallax2": apparent2 - x2,

        "parallaxLengthError":
            apparent_length - true_length,

        "roundingError":
            measured_length - apparent_length,

        "totalError":
            measured_length - true_length,

        "readingUncertainty": d / 2,

        "lengthUncertainty": d,

        "percentageUncertainty": (
            100 * d / abs(measured_length)
            if measured_length != 0
            else None
        )
    }

    return p, results
