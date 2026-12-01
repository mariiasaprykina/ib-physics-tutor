from skills.translations import (
    skill_text,
    show_english_terms
)


def localized_text(text):

    if not isinstance(text, str):
        return text

    return skill_text(text)


def localized_term(text):

    translated = localized_text(text)

    if (
        show_english_terms()
        and translated != text
    ):
        return f"{translated} ({text})"

    return translated


def localized_options(options):

    return [
        localized_text(option)
        for option in options
    ]
