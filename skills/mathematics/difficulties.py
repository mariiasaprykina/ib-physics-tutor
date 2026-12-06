DIFFICULTIES = {
    "variable_identification": {
        "title": "Identifying variables",
        "prerequisites": ["I1.05", "I1.06"]
    },
    "experimental_control": {
        "title": "Controlling experimental variables",
        "prerequisites": ["I1.07"]
    },
    "algebraic_rearrangement": {
        "title": "Rearranging equations",
        "prerequisites": ["T3.03", "T3.04"]
    },
    "mathematical_transformation": {
        "title": "Selecting transformations",
        "prerequisites": ["T3.07", "T3.08"]
    },
    "gradient_interpretation": {
        "title": "Interpreting the gradient",
        "prerequisites": ["T3.16"]
    },
    "units_and_dimensions": {
        "title": "Units and dimensions",
        "prerequisites": ["T3.11", "T3.13"]
    },
    "physical_calculation": {
        "title": "Calculating physical parameters",
        "prerequisites": ["T3.04", "T3.16"]
    }
}


STAGE_DIFFICULTIES = {
    0: ["variable_identification"],
    1: ["experimental_control"],
    2: [
        "algebraic_rearrangement",
        "mathematical_transformation"
    ],
    3: [
        "gradient_interpretation",
        "units_and_dimensions"
    ],
    4: [
        "physical_calculation",
        "algebraic_rearrangement"
    ]
}


def get_possible_difficulties(stage):

    return [
        {
            "id": difficulty_id,
            **DIFFICULTIES[difficulty_id]
        }
        for difficulty_id in
        STAGE_DIFFICULTIES.get(stage, [])
    ]


# Extended linearisation difficulties

EXTENDED_DIFFICULTIES = {
    5: [
        {
            "id": "transformed_variable_units",
            "title": "Determining units of transformed variables",
            "prerequisites": ["T3.11", "T3.13"]
        },
        {
            "id": "gradient_dimensional_analysis",
            "title": "Determining gradient units",
            "prerequisites": ["T3.13", "T3.16"]
        }
    ],
    6: [
        {
            "id": "intercept_interpretation",
            "title": "Interpreting the physical meaning of an intercept",
            "prerequisites": ["T3.17", "T3.03"]
        },
        {
            "id": "theoretical_experimental_intercept",
            "title": "Distinguishing theoretical and experimental intercepts",
            "prerequisites": ["T3.17", "T3.22"]
        }
    ]
}

_original_get_possible_difficulties = get_possible_difficulties

def get_possible_difficulties(stage):
    if stage in EXTENDED_DIFFICULTIES:
        return EXTENDED_DIFFICULTIES[stage]

    return _original_get_possible_difficulties(stage)
