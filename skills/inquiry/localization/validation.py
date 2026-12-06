import re
from collections import Counter


FORMULA_PATTERN = re.compile(
    r"\$\$.*?\$\$"
    r"|\$(?:\\.|[^$\n])+?\$"
    r"|\\\(.*?\\\)"
    r"|\\\[.*?\\\]",
    re.DOTALL
)

PLACEHOLDER_PATTERN = re.compile(
    r"(?<!\{)\{[a-zA-Z_]\w*\}(?!\})"
)


def extract_formulas(text):
    return Counter(FORMULA_PATTERN.findall(text))


def extract_placeholders(text):
    prose = FORMULA_PATTERN.sub("", text)
    return Counter(PLACEHOLDER_PATTERN.findall(prose))


def validate_translation(original, translated):

    errors = []

    if not isinstance(translated, str):
        return ["Invalid translation type"]

    if not translated.strip():
        return ["Empty translation"]

    if extract_formulas(original) != extract_formulas(translated):
        errors.append("Mathematical formulas changed")

    if extract_placeholders(original) != extract_placeholders(translated):
        errors.append("Placeholders changed")

    return errors


def validate_batch(translations):

    errors = {}

    for original, translated in translations.items():

        problems = validate_translation(
            original,
            translated
        )

        if problems:
            errors[original] = problems

    return errors
