UNIT_OPTIONS = [
    "m",
    "s",
    "m/s",
    "m²/s²",
    "N",
    "N^0.5",
    "kg",
    "m²",
    "m^-2",
    "ohm",
    "ohm^-1",
    "Bq",
    "s^-1",
    "dimensionless",
]


GRADIENT_OPTIONS = {
    "LIN-A01": [
        "m/r",
        "sqrt(m/r)",
        "m*r",
        "r/m",
        "m",
        "r",
    ],

    "LIN-A02": [
        "4rhoL/pi",
        "pi/(4rhoL)",
        "rho",
        "4rho/(pi*L)",
        "L",
    ],

    "LIN-A03": [
        "-lambda",
        "lambda",
        "A0",
        "1/lambda",
        "ln(A0/Aref)",
    ]
}


INTERCEPT_OPTIONS = {
    "zero_theoretical_intercept":
        "The theoretical intercept is zero.",

    "log_initial_activity":
        "The logarithm of the initial activity "
        "relative to the reference activity.",

    "gradient":
        "The gradient of the graph.",

    "measurement_uncertainty":
        "The uncertainty of the measurements."
}


STAGES = [
    "Experimental variables",
    "Controlled variables",
    "Mathematical transformation",
    "Units of transformed variables",
    "Gradient interpretation",
    "Physical parameter calculation",
    "Intercept interpretation",
]
