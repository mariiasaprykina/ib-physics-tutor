from skills.inquiry.tutor.adaptive import (
    determine_support,
    get_support_instruction
)

from skills.inquiry.tutor.student_profile import (
    build_student_profile
)

ADAPTIVE_VERSION = "1.0"


def prepare_adaptive_support(
    skill_id,
    requested_action="custom",
    unsuccessful_attempts=0,
    repeated_difficulty=False
):

    profile_available = True

    try:

        profile = build_student_profile(skill_id)

    except Exception as error:

        print(
            "Student profile error:",
            type(error).__name__
        )

        profile_available = False

        profile = {
            "completed_tasks": 0,
            "independent_successes": 0
        }

    support = determine_support(
        completed_tasks=profile["completed_tasks"],
        independent_successes=profile["independent_successes"],
        unsuccessful_attempts=unsuccessful_attempts,
        repeated_difficulty=repeated_difficulty,
        requested_action=requested_action
    )

    return {
        "support_level": support.level,
        "support_reason": support.reason,
        "adaptive_version": ADAPTIVE_VERSION,
        "instruction": get_support_instruction(support),
        "student_profile": profile,
        "profile_available": profile_available
    }
