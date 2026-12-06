from skills.translations import skill_text


def localized_option(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return skill_text(value)

    return str(value)


def localized_mapping(labels):
    def formatter(value):
        return skill_text(labels.get(value, str(value)))

    return formatter


def localized_message(template, **values):
    return skill_text(template, **values)
