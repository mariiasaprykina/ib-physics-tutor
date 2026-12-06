from skills.mathematics.difficulties import get_possible_difficulties

from skills.mathematics.prerequisites import (
    get_prerequisites,
)


STAGE_OBJECTIVES = {
    0: "Identify independent and dependent variables.",
    1: "Identify controlled experimental variables.",
    2: "Select transformations that linearise the physical model.",
    3: "Interpret the physical meaning of the gradient.",
    4: "Calculate a physical quantity from the gradient."
}


def build_mathematics_context(
    task,
    stage,
    accepted_pair=None,
):

    context = {
        "mode": "practice",
        "skill_id": "T3.27",
        "skill_title": "Graph linearisation",
        "task_id": task["id"],
        "level": task["level"],
        "title": task["title"],
        "description": task["description"],
        "stage": stage,
        "possible_difficulties":
            get_possible_difficulties(stage),
        "learning_objective": STAGE_OBJECTIVES[stage],
        "physical_model": task["model"],
        "measurements": task["measurements"],
        "x_variable": task["x"],
        "y_variable": task["y"],
        "prerequisites": get_prerequisites(
            "T3.27", stage
        ),
        "teaching_instructions": [
            "Focus only on the current learning objective.",
            "Do not reveal the final answer.",
            "Ask one guiding question at a time.",
            "Distinguish physical variables from transformed variables.",
            "Explain the physical meaning of mathematical operations.",
            "Use a simpler analogous example when necessary.",
            "Return to the original task after prerequisite support.",
            "Do not invent IB examination references."
        ]
    }

    if accepted_pair is not None:

        context["accepted_transformation"] = (
            accepted_pair
        )

    return context


# Extended linearisation objectives

STAGE_OBJECTIVES.update({
    5: (
        "Determine the units of transformed variables "
        "and derive gradient units using dimensional analysis."
    ),
    6: (
        "Interpret the theoretical and experimental intercept "
        "in the context of the selected physical model, "
        "considering extrapolation and measurement uncertainty."
    )
})
