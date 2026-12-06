PREREQUISITES = {
    "T3.27": {
        0: [
            {
                "skill_id": "I1.05",
                "title": "Independent variables"
            },
            {
                "skill_id": "I1.06",
                "title": "Dependent variables"
            }
        ],
        1: [
            {
                "skill_id": "I1.07",
                "title": "Controlled variables"
            }
        ],
        2: [
            {
                "skill_id": "T3.03",
                "title": "Algebraic manipulation"
            },
            {
                "skill_id": "T3.07",
                "title": "Exponents and logarithms"
            },
            {
                "skill_id": "T3.08",
                "title": "Direct and inverse proportionality"
            }
        ],
        3: [
            {
                "skill_id": "T3.16",
                "title": "Gradient"
            },
            {
                "skill_id": "T3.13",
                "title": "Dimensional analysis"
            }
        ],
        4: [
            {
                "skill_id": "T3.04",
                "title": "Solving equations"
            },
            {
                "skill_id": "T3.16",
                "title": "Gradient"
            }
        ]
    }
}


def get_prerequisites(skill_id, stage):

    return PREREQUISITES.get(
        skill_id, {}
    ).get(stage, [])


# Extended linearisation prerequisites

PREREQUISITES["T3.27"].update({
    5: [
        {
            "skill_id": "T3.11",
            "title": "SI units"
        },
        {
            "skill_id": "T3.13",
            "title": "Dimensional analysis"
        },
        {
            "skill_id": "T3.16",
            "title": "Gradient"
        }
    ],
    6: [
        {
            "skill_id": "T3.17",
            "title": "Intercepts"
        },
        {
            "skill_id": "T3.22",
            "title": "Extrapolation"
        },
        {
            "skill_id": "T3.03",
            "title": "Algebraic manipulation"
        }
    ]
})
