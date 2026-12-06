from .dataset import (
    Variable,
    ExperimentalDataset
)


EXAMPLES = {
    "Simple pendulum": {
        "x": ("Length", "L", "m"),
        "y": ("Period", "T", "s"),
        "points": [
            (0.20, 0.90, 0.001, 0.02),
            (0.40, 1.27, 0.001, 0.02),
            (0.60, 1.55, 0.001, 0.02),
            (0.80, 1.79, 0.001, 0.02),
            (1.00, 2.01, 0.001, 0.02)
        ]
    },

    "Hooke's law": {
        "x": ("Extension", "x", "m"),
        "y": ("Force", "F", "N"),
        "points": [
            (0.02, 0.41, 0.001, 0.05),
            (0.04, 0.79, 0.001, 0.05),
            (0.06, 1.22, 0.001, 0.05),
            (0.08, 1.59, 0.001, 0.05),
            (0.10, 2.01, 0.001, 0.05)
        ]
    },

    "Uniform acceleration": {
        "x": ("Time", "t", "s"),
        "y": ("Displacement", "s", "m"),
        "points": [
            (1, 0.81, 0.02, 0.05),
            (2, 3.19, 0.02, 0.05),
            (3, 7.21, 0.02, 0.05),
            (4, 12.79, 0.02, 0.05),
            (5, 20.02, 0.02, 0.05)
        ]
    },

    "Boyle's law": {
        "x": ("Volume", "V", "cm³"),
        "y": ("Pressure", "p", "kPa"),
        "points": [
            (20, 151, 0.5, 2),
            (30, 101, 0.5, 2),
            (40, 75, 0.5, 2),
            (50, 60, 0.5, 2),
            (60, 50, 0.5, 2)
        ]
    },

    "Inverse square law": {
        "x": ("Distance", "r", "m"),
        "y": ("Intensity", "I", "W/m²"),
        "points": [
            (0.2, 25.1, 0.005, 0.3),
            (0.3, 11.2, 0.005, 0.3),
            (0.4, 6.3, 0.005, 0.3),
            (0.5, 4.1, 0.005, 0.3),
            (0.6, 2.8, 0.005, 0.3)
        ]
    },

    "Capacitor discharge": {
        "x": ("Time", "t", "s"),
        "y": ("Voltage", "U", "V"),
        "points": [
            (0, 5.00, 0.02, 0.03),
            (1, 3.03, 0.02, 0.03),
            (2, 1.84, 0.02, 0.03),
            (3, 1.12, 0.02, 0.03),
            (4, 0.68, 0.02, 0.03)
        ]
    }
}


def get_example(name):

    config = EXAMPLES[name]

    dataset = ExperimentalDataset(
        title=name,
        x_variable=Variable(*config["x"]),
        y_variable=Variable(*config["y"]),
        measurements=[]
    )

    for point in config["points"]:
        dataset.add_measurement(*point)

    return dataset


def get_example_names():
    return list(EXAMPLES.keys())
