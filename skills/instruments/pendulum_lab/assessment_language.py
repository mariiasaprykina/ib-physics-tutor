import streamlit as st


LANGUAGE_NAMES = {
    "en": "English",
    "sk": "Slovak",
    "uk": "Ukrainian",
    "ru": "Russian",
}


def get_assessment_language():

    language = st.session_state.get(
        "ai_language", "auto"
    )

    if language == "auto":
        language = st.session_state.get(
            "ui_language", "en"
        )

    if language not in LANGUAGE_NAMES:
        language = "en"

    return language


def get_assessment_language_instruction():

    language = get_assessment_language()
    name = LANGUAGE_NAMES[language]

    return f"""
LANGUAGE POLICY

Write all student-facing feedback in {name}.

The student may submit answers in any language.

Evaluate scientific understanding independently
of the language used by the student.

Do not penalize grammar or spelling unless
the scientific meaning becomes ambiguous.

Apply the same scientific assessment criteria
and scoring rubric in every language.

Keep all JSON keys, section identifiers,
scores and numerical values unchanged.

Preserve mathematical formulas, physical
symbols and SI units.

Translate strengths, improvement suggestions
and guiding questions into {name}.

Do not provide complete model answers.
Use formative feedback to support independent
scientific reasoning.
"""
