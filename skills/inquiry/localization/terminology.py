import json
from pathlib import Path

GLOSSARY_PATH = (
    Path(__file__).resolve().parents[3]
    / "knowledge"
    / "terminology"
    / "physics_core.json"
)

CORE_LANGUAGES = ("sk", "uk", "ru")


def load_terminology():

    data = json.loads(
        GLOSSARY_PATH.read_text(encoding="utf-8")
    )

    for term, translations in data.items():

        if not isinstance(translations, dict):
            raise ValueError(f"Invalid term: {term}")

        for language in CORE_LANGUAGES:

            value = translations.get(language)

            if not isinstance(value, str) or not value.strip():

                raise ValueError(
                    f"Missing terminology: {term}, {language}"
                )

    return data


TERMINOLOGY = load_terminology()


def get_term(english, language_code):

    return TERMINOLOGY.get(
        english, {}
    ).get(language_code, english)


def get_terminology_instruction(language_code):

    entries = [
        f"{english} = {translations[language_code]}"
        for english, translations in TERMINOLOGY.items()
        if language_code in translations
    ]

    if not entries:
        return ""

    return (
        "Use the following terminology consistently "
        "in the context of IB Physics, mathematical graphs "
        "and experimental physics.\n"
        "Use standard school physics terminology "
        "appropriate to the target language.\n"
        "Adapt grammatical forms when necessary.\n"
        "Respect the physical context of each term.\n"
        "Distinguish electric potential from potential difference.\n"
        "Distinguish magnetic flux density B from magnetic "
        "field strength H and magnetic flux.\n"
        "Distinguish electrical resistance from resistivity.\n"
        "Distinguish electromotive force from mechanical force.\n"
        "Preserve the physical dimensions and SI units "
        "of every quantity.\n"
        "Treat glossary entries as preferred scientific terminology, "
        "not literal word-for-word replacements.\n"
        "Distinguish scalar and vector quantities.\n"
        "Use grammatically correct cases, gender and number.\n"
        "Prefer established national school physics terminology "
        "over literal translations and foreign loanwords.\n"
        "Gradient and intercept refer to mathematical "
        "graphs unless another context is specified.\n"
        + "\n".join(entries)
    )
