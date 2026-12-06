import json
from pathlib import Path
from functools import lru_cache

import streamlit as st

LOCALES = Path(__file__).parent / "locales"


@lru_cache(maxsize=15)
def load_locale(language):
    path = LOCALES / f"{language}.json"

    if not path.exists():
        return {}

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def skill_text(text, **values):
    language = st.session_state.get(
        "ui_language", "en"
    )

    dictionary = load_locale(language)
    translated = dictionary.get(text, text)

    if not values:
        return translated

    try:
        return translated.format(**values)
    except (KeyError, ValueError, IndexError):
        return text.format(**values)


def show_english_terms():
    return st.session_state.get(
        "keep_english_terms", True
    )
