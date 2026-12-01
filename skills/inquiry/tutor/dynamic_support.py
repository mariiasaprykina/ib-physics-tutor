from dataclasses import dataclass

DYNAMIC_VERSION = "1.0"


@dataclass(frozen=True)
class DynamicSupport:

    level: int
    consecutive_successes: int = 0
    consecutive_difficulties: int = 0
    reason: str = "initial"


def update_support(state, event):

    level = state.level

    if not 1 <= level <= 4:
        raise ValueError("Invalid support level")

    successes = state.consecutive_successes
    difficulties = state.consecutive_difficulties

    if event == "difficulty":

        difficulties += 1
        successes = 0

        return DynamicSupport(
            level=min(4, level + 1),
            consecutive_difficulties=difficulties,
            reason="difficulty_detected"
        )

    if event == "success":

        successes += 1

        if successes >= 2:

            return DynamicSupport(
                level=max(1, level - 1),
                reason="demonstrated_understanding"
            )

        return DynamicSupport(
            level=level,
            consecutive_successes=successes,
            reason="successful_step"
        )

    if event == "request_more_help":

        return DynamicSupport(
            level=min(4, level + 1),
            reason="additional_help_requested"
        )

    if event == "neutral":

        return state

    raise ValueError("Unsupported event")
