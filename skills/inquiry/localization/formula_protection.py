import re

from skills.inquiry.localization.si_notation import SI_UNITS

from skills.inquiry.localization.validation import (
    FORMULA_PATTERN,
    PLACEHOLDER_PATTERN,
)

PLAIN_EQUATIONS = re.compile(
    r"(?<!\w)Y\s*=\s*mX\s*\+\s*c(?!\w)"
    r"|(?<!\w)Y\s*=\s*4X\s*\+\s*2(?!\w)"
)


KNOWN_UNITS = sorted(
    set(SI_UNITS.values()),
    key=len,
    reverse=True
)

UNIT_PATTERN = re.compile(
    r"\((?:" +
    "|".join(re.escape(unit) for unit in KNOWN_UNITS) +
    r")\)"
)

ADDITIONAL_EQUATIONS = re.compile(
    r"(?<!\w)T\s*=\s*t\s*/\s*N(?!\w)"
    r"|(?<!\w)F\s*=\s*ma(?!\w)"
    r"|(?<!\w)F\s*=\s*kx(?!\w)"
    r"|(?<!\w)V\s*=\s*IR(?!\w)"
    r"|(?<!\w)pV\s*=\s*nRT(?!\w)"
    r"|(?<!\w)T²\s*=\s*\(4π²/g\)\s*L(?!\w)"
)


STANDALONE_EXPRESSIONS = re.compile(
    r"(?<!\w)4π²(?!\w)"
    r"|(?<!\w)2π(?!\w)"
    r"|(?<!\w)nRT(?!\w)"
    r"|(?<!\w)R²(?!\w)"
)

PROTECTED_PATTERN = re.compile(
    "|".join([
        FORMULA_PATTERN.pattern,
        PLACEHOLDER_PATTERN.pattern,
        PLAIN_EQUATIONS.pattern,
        ADDITIONAL_EQUATIONS.pattern,
        UNIT_PATTERN.pattern,
        STANDALONE_EXPRESSIONS.pattern,
    ]),
    re.DOTALL
)


def protect_formulas(text):
    protected = {}

    def replace(match):
        index = len(protected)
        token = f"__PHYSICS_FORMULA_{index}__"

        while token in text or token in protected:
            index += 1
            token = f"__PHYSICS_FORMULA_{index}__"

        protected[token] = match.group(0)

        return token

    result = PROTECTED_PATTERN.sub(replace, text)

    return result, protected


def restore_formulas(text, protected):
    for token, formula in protected.items():

        if text.count(token) != 1:
            raise ValueError(
                f"Protected token changed: {token}"
            )

        text = text.replace(token, formula, 1)

    return text
