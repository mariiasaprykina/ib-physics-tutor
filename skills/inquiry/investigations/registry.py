INVESTIGATIONS = {
    "LEN-RULER-01": {
        "id": "LEN-RULER-01",
        "title": "Investigating parallax error",
        "description": (
            "Investigate how object thickness "
            "affects parallax length error."
        ),
        "topic": "Measurement",
        "tool_skill": "T1.01",
        "levels": ["SL", "HL"],
        "available": True,
        "data_type": "simulated",
        "model_version": "1.0",
        "inquiry_skills": [
            "I1.01",
            "I1.03",
            "I1.04",
            "I1.05",
            "I1.06",
            "I1.07",
            "I1.08",
            "I1.09",
            "I1.10"
        ]
    },
    "MECH-PENDULUM-01": {
        "id": "MECH-PENDULUM-01",
        "title": "Simple pendulum",
        "description": (
            "Investigate the relationship "
            "between pendulum length and period."
        ),
        "topic": "Mechanics",
        "levels": ["SL", "HL"],
        "available": False
    },
    "MECH-SPRING-01": {
        "id": "MECH-SPRING-01",
        "title": "Hooke's law",
        "description": (
            "Investigate the relationship "
            "between applied force and extension."
        ),
        "topic": "Mechanics",
        "levels": ["SL", "HL"],
        "available": False
    }
}


def get_investigation_definition(experiment_id):
    return INVESTIGATIONS.get(experiment_id)


def get_available_investigations():
    return [
        item
        for item in INVESTIGATIONS.values()
        if item.get("available")
    ]
