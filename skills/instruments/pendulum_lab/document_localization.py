from skills.inquiry.localization.si_notation import (
    preserve_si_units
)

from skills.translations import skill_text


PROTECTED_SYMBOLS = frozenset({
    "L (m)",
    "N",
    "t (s)",
    "T (s)",
    "g (m/s²)",
    "dL (m)",
    "dt (s)",
    "dT (s)",
    "ΔL (m)",
    "ΔT (s)",
    "R²:"
})


def document_text(text, **values):

    if text in PROTECTED_SYMBOLS:
        return text

    translated = skill_text(text, **values)

    return preserve_si_units(translated)


def document_headers(headers):
    return [
        document_text(header)
        for header in headers
    ]


def document_instructions(instructions):
    return [
        document_text(instruction)
        for instruction in instructions
    ]


def document_answer(answer):

    if answer is None or not str(answer).strip():
        return document_text("Not completed")

    return str(answer)
