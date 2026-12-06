def format_transformed_symbol(
    symbol,
    transformation,
    reference_symbol=None,
):

    name = getattr(
        transformation,
        "name",
        str(transformation)
    ).upper()

    if name == "IDENTITY":
        return symbol

    if name == "SQUARE":
        return rf"{{{symbol}}}^2"

    if name == "CUBE":
        return rf"{{{symbol}}}^3"

    if name == "SQRT":
        return rf"\sqrt{{{symbol}}}"

    if name == "RECIPROCAL":
        return rf"\frac{{1}}{{{symbol}}}"

    if name == "INVERSE_SQUARE":
        return rf"\frac{{1}}{{{{{symbol}}}^2}}"

    if name in ("LN", "LOG10"):

        if reference_symbol is None:
            reference_symbol = rf"{symbol}_{{\mathrm{{ref}}}}"

        operator = r"\ln" if name == "LN" else r"\log_{10}"

        return (
            rf"{operator}\left("
            rf"\frac{{{symbol}}}{{{reference_symbol}}}"
            rf"\right)"
        )

    raise ValueError(
        f"Unsupported transformation: {name}"
    )


def format_plot_text(value):

    import re
    from html import escape

    value = str(value).strip()

    replacements = {
        "ohm": "Ω",
        "^0.5": "½",
    }

    for old, new in replacements.items():
        value = value.replace(old, new)

    value = escape(value)

    value = re.sub(
        r"\^(-?\d+)",
        r"<sup>\1</sup>",
        value
    )

    value = value.replace("½", "<sup>1/2</sup>")

    return value


def format_plot_axis(variable):

    symbol = format_plot_text(variable.symbol)
    unit = format_plot_text(variable.unit or "")

    if unit:
        return f"{symbol} ({unit})"

    return symbol
