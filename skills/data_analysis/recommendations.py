RECOMMENDATIONS = {

    "GA.01": {
        "title": "Identifying variables",
        "action": "Practise identifying independent, dependent and controlled variables.",
        "mode": "Learn"
    },

    "GA.02": {
        "title": "Graph linearization",
        "action": "Explore how different mathematical transformations affect the shape of a graph.",
        "mode": "Learn"
    },

    "GA.03": {
        "title": "Best-fit line",
        "action": "Practise drawing a straight line that represents the overall trend of experimental data.",
        "mode": "Practice"
    },

    "GA.04": {
        "title": "Gradient calculation",
        "action": "Select two widely separated points on the best-fit line and calculate the gradient.",
        "mode": "Practice"
    },

    "GA.05": {
        "title": "Intercept",
        "action": "Practise determining the intercept and explaining its physical significance.",
        "mode": "Practice"
    },

    "GA.06": {
        "title": "Extreme gradients",
        "action": "Construct the steepest and shallowest acceptable lines using uncertainty rectangles.",
        "mode": "Practice"
    },

    "GA.07": {
        "title": "Gradient uncertainty",
        "action": "Calculate gradient uncertainty using maximum and minimum acceptable gradients.",
        "mode": "Practice"
    },

    "GA.08": {
        "title": "Physical interpretation",
        "action": "Connect the gradient of a linearized graph to the physical equation and its parameters.",
        "mode": "Learn"
    },

    "GA.09": {
        "title": "Physical units",
        "action": "Determine gradient units from the units of the transformed horizontal and vertical axes.",
        "mode": "Practice"
    },

    "GA.10": {
        "title": "Scientific conclusion",
        "action": "Write conclusions supported by numerical results, experimental evidence and uncertainties.",
        "mode": "Research"
    }
}


def generate_recommendations(profile, limit=3):

    recommendations = []

    for skill_id, skill in profile.items():

        if skill_id not in RECOMMENDATIONS:
            continue

        latest = skill.get("latest")
        average = skill.get("average")
        attempts = skill.get("attempts", 0)

        if latest is None:

            priority = 1
            status = "Not assessed"

        elif latest < 50:

            priority = 4
            status = "Needs targeted practice"

        elif latest < 80:

            priority = 3
            status = "Developing"

        elif average is not None and average < 70:

            priority = 2
            status = "Needs consolidation"

        else:

            continue

        recommendations.append({
            "skill_id": skill_id,
            **RECOMMENDATIONS[skill_id],
            "priority": priority,
            "status": status,
            "latest_score": latest,
            "attempts": attempts
        })

    recommendations.sort(
        key=lambda item: (
            -item["priority"],
            item["latest_score"]
            if item["latest_score"] is not None
            else 100,
            item["skill_id"]
        )
    )

    return recommendations[:limit]
