from dataclasses import dataclass


@dataclass(frozen=True)
class SupportProfile:

    level: int
    reason: str


SUPPORT_INSTRUCTIONS = {
    1: """
Provide minimal guidance.
Ask one focused guiding question.
Encourage independent reasoning.
Do not provide a complete solution.
""",

    2: """
Provide conceptual guidance.
Explain one relevant prerequisite concept.
Connect it to the student's task.
Ask one guiding question.
""",

    3: """
Provide structured scaffolding.
Break the task into smaller steps.
Offer a structure with blanks if useful.
Let the student complete each step.
Do not complete the current task.
""",

    4: """
Provide intensive scaffolding.
Identify missing prerequisite knowledge.
Use a simpler analogous example.
Explain one step at a time.
Check understanding before continuing.
Do not provide the final answer
to the current task.
"""
}


def determine_support(
    completed_tasks=0,
    independent_successes=0,
    unsuccessful_attempts=0,
    repeated_difficulty=False,
    requested_action="custom"
):

    if repeated_difficulty or unsuccessful_attempts >= 3:

        return SupportProfile(
            level=4,
            reason="repeated_difficulty"
        )

    if unsuccessful_attempts >= 2:

        return SupportProfile(
            level=3,
            reason="multiple_unsuccessful_attempts"
        )

    if requested_action == "structure":

        return SupportProfile(
            level=3,
            reason="structure_requested"
        )

    if requested_action in ("concept", "example"):

        return SupportProfile(
            level=2,
            reason="conceptual_support_requested"
        )

    if (
        completed_tasks >= 3
        and independent_successes / completed_tasks >= 0.8
        and unsuccessful_attempts == 0
    ):

        return SupportProfile(
            level=1,
            reason="previous_independent_success"
        )

    return SupportProfile(
        level=2,
        reason="default_support"
    )


def get_support_instruction(profile):

    return (
        f"Adaptive support level: {profile.level}\n"
        + SUPPORT_INSTRUCTIONS[profile.level]
    )
