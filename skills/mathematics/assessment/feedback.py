RECOMMENDATIONS = {
    "variables": {
        "skills": ["I1.05", "I1.06"],
        "message": (
            "Review independent and dependent variables."
        )
    },
    "controlled": {
        "skills": ["I1.07"],
        "message": (
            "Review the role of controlled variables."
        )
    },
    "transformation": {
        "skills": ["T3.03", "T3.07", "T3.08", "T3.27"],
        "message": (
            "Practise rearranging physical equations "
            "into a linear form."
        )
    },
    "units": {
        "skills": ["T3.11", "T3.13"],
        "message": (
            "Review units of transformed quantities "
            "and dimensional analysis."
        )
    },
    "gradient": {
        "skills": ["T3.16"],
        "message": (
            "Practise interpreting the physical "
            "meaning of a gradient."
        )
    },
    "calculation": {
        "skills": ["T3.04", "T3.16"],
        "message": (
            "Practise extracting physical parameters "
            "from experimental gradients."
        )
    },
    "intercept": {
        "skills": ["T3.17"],
        "message": (
            "Review the physical interpretation "
            "of the intercept."
        )
    }
}


def get_recommendations(result):

    recommendations = []

    for competency, score in result["scores"].items():

        maximum = result["maximum"][competency]

        if score < maximum:

            recommendations.append({
                "competency": competency,
                "score": score,
                "maximum": maximum,
                "priority": (
                    "high" if score == 0 else "medium"
                ),
                **RECOMMENDATIONS[competency]
            })

    return sorted(
        recommendations,
        key=lambda item: (
            item["score"] / item["maximum"]
        )
    )
