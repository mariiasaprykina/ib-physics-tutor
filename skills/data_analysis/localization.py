from skills.translations import skill_text


def transformation_label(value):

    raw = getattr(value, "value", value)

    return skill_text(str(raw))


def graph_label(value):

    return skill_text(str(value))


def variable_label(variable):

    symbol = variable.symbol
    unit = variable.unit

    if unit:
        return f"{symbol} ({unit})"

    return symbol
