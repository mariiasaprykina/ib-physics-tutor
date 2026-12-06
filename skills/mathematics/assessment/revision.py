REVISION_MAP = {

    "T3.27.A01": [
        ("I1.05", "Independent variables"),
        ("I1.06", "Dependent variables")
    ],

    "T3.27.A02": [
        ("I1.07", "Controlled variables")
    ],

    "T3.27.A03": [
        ("T3.03", "Algebraic manipulation"),
        ("T3.07", "Exponents and logarithms"),
        ("T3.08", "Direct and inverse proportionality")
    ],

    "T3.27.A04": [
        ("T3.11", "SI units"),
        ("T3.13", "Dimensional analysis")
    ],

    "T3.27.A05": [
        ("T3.16", "Gradient")
    ],

    "T3.27.A06": [
        ("T3.04", "Solving equations"),
        ("T3.16", "Gradient")
    ],

    "T3.27.A07": [
        ("T3.17", "Intercepts"),
        ("T3.22", "Extrapolation")
    ]
}


def recommend_revision(competencies):

    recommendations = []

    for competency in competencies:

        percentage = competency["percentage"]

        if percentage is None:
            continue

        if percentage >= 80:
            continue

        recommendations.append({
            "competency": competency["title"],
            "competency_id": competency["competency_id"],
            "percentage": percentage,
            "observations": competency["observations"],
            "priority": (
                "high" if percentage < 50
                else "medium"
            ),
            "skills": REVISION_MAP.get(
                competency["competency_id"], []
            )
        })

    return sorted(
        recommendations,
        key=lambda item: item["percentage"]
    )
