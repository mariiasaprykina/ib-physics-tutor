from skills.translations import skill_text


def measurement_label(value):
    return skill_text(str(value))


def mode_label(value):

    labels = {
        "scale": "Scale reading",
        "parallax": "Parallax",
        "uncertainty": "Measurement uncertainty",
    }

    return skill_text(labels.get(value, value))


def localized_dataframe(frame):

    result = frame.copy()

    if "Mode" in result.columns:
        result["Mode"] = result["Mode"].map(mode_label)

    return result.rename(
        columns=measurement_label
    )
