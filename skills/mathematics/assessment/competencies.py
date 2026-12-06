ASSESSMENT_COMPETENCIES = {

    "variables": {
        "id": "T3.27.A01",
        "title": "Experimental variables",
        "maximum": 2
    },

    "controlled": {
        "id": "T3.27.A02",
        "title": "Controlled variables",
        "maximum": 2
    },

    "transformation": {
        "id": "T3.27.A03",
        "title": "Mathematical transformation",
        "maximum": 2
    },

    "units": {
        "id": "T3.27.A04",
        "title": "Units",
        "maximum": 2
    },

    "gradient": {
        "id": "T3.27.A05",
        "title": "Gradient interpretation",
        "maximum": 2
    },

    "calculation": {
        "id": "T3.27.A06",
        "title": "Physical calculation",
        "maximum": 3
    },

    "intercept": {
        "id": "T3.27.A07",
        "title": "Intercept interpretation",
        "maximum": 2
    }
}


def get_assessment_maximum():

    return sum(
        competency["maximum"]
        for competency in ASSESSMENT_COMPETENCIES.values()
    )


def get_assessment_competency(key):

    return ASSESSMENT_COMPETENCIES[key]
