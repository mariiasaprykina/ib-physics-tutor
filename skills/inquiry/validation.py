def validate_investigation(investigation, observations):

    independent = investigation.get("independent_variable")
    dependent = investigation.get("dependent_variable")
    controls = investigation.get("controlled_variables") or []

    valid_variables = (
        bool(independent)
        and bool(dependent)
        and independent != dependent
        and bool(controls)
        and independent not in controls
        and dependent not in controls
    )

    thickness_values = {
        row["parameters"]["h"]
        for row in observations
        if row.get("mode") == "parallax"
        and "h" in row.get("parameters", {})
    }

    def has_text(field):
        return bool(
            str(investigation.get(field) or "").strip()
        )

    checks = [
        (
            "Research question",
            has_text("research_question")
        ),
        (
            "Hypothesis",
            has_text("hypothesis")
        ),
        (
            "Variables",
            valid_variables
        ),
        (
            "Experimental procedure",
            has_text("procedure")
        ),
        (
            "Data collection",
            len(thickness_values) >= 5
        ),
        (
            "Graph analysis",
            has_text("graph_analysis")
        ),
        (
            "Scientific conclusion",
            has_text("conclusion")
        ),
        (
            "Evaluation",
            has_text("evaluation")
        )
    ]

    return {
        "checks": checks,
        "completed": sum(
            bool(value) for _, value in checks
        ),
        "total": len(checks),
        "ready": all(
            value for _, value in checks
        )
    }
