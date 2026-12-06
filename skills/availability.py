SKILL_AVAILABILITY = {
    "T3.27": {
        "learn": True,
        "explore": True,
        "practice": True,
        "assessment": True,
    },
    "T1.01": {
        "explore": True,
        "practice": True,
        "assessment": True,
    },
    "I1.01": {
        "explore": True,
        "practice": True,
    },
    "I1.05": {
        "explore": True,
        "practice": True,
    },
    "I1.06": {
        "explore": True,
        "practice": True,
    },
    "I1.07": {
        "explore": True,
        "practice": True,
    },
    "I1.08": {
        "explore": True,
        "practice": True,
    },
}


def get_skill_availability(skill_id):
    return SKILL_AVAILABILITY.get(skill_id, {})


def get_available_modes(skill_id):
    return [
        mode
        for mode, available
        in get_skill_availability(skill_id).items()
        if available
    ]
