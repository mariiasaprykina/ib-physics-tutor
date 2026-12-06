import streamlit as st

from skills.inquiry.localization.terminology import (
    get_terminology_instruction
)

from skills.inquiry.localization.terminology_retrieval import (
    build_relevant_terminology
)


from skills.inquiry.localization.pedagogical_terminology import (
    get_pedagogical_instruction
)


def get_contextual_terminology(
    language_code,
    question="",
    topic=""
):

    scientific = _get_scientific_terminology(
        language_code,
        question,
        topic
    )

    pedagogical = get_pedagogical_instruction(
        language_code
    )

    return "\n\n".join(
        item for item in (scientific, pedagogical)
        if item
    )


def _get_scientific_terminology(
    language_code,
    question="",
    topic=""
):

    if language_code not in ("sk", "uk", "ru"):
        return ""

    search_text = f"{question} {topic}".strip()

    if search_text:

        relevant = build_relevant_terminology(
            search_text,
            language_code,
            limit=30
        )

        if relevant:

            return (
                "Use the following preferred scientific "
                "terminology where relevant.\n"
                "Adapt grammatical forms to the context.\n"
                "Do not introduce unrelated concepts.\n"
                + relevant
            )

    return get_terminology_instruction(language_code)


def get_ai_terminology_context(
    question="",
    topic=""
):

    language = st.session_state.get(
        "ai_language", "auto"
    )

    keep_english = st.session_state.get(
        "keep_english_terms", True
    )

    instructions = []

    if language == "auto":

        fallback = st.session_state.get(
            "ui_language", "en"
        )

        instructions.append(
            "Detect the language of the student's "
            "latest meaningful message. "
            f"Fallback language code: {fallback}."
        )

        for code in ("sk", "uk", "ru"):

            terminology = get_contextual_terminology(
                code,
                question,
                topic
            )

            if terminology:

                instructions.append(
                    f"Only when responding in language "
                    f"{code}:\n{terminology}"
                )

    else:

        instructions.append(
            get_contextual_terminology(
                language,
                question,
                topic
            )
        )

    if keep_english:

        instructions.append(
            "When responding in a non-English language, "
            "include the original English IB Physics "
            "term in parentheses when introducing "
            "an important scientific concept."
        )

    else:

        instructions.append(
            "Do not routinely duplicate scientific "
            "terminology in English."
        )

    instructions.append(
        "Use established national school physics "
        "terminology rather than literal translations. "
        "Respect the physical context of each term. "
        "Distinguish scalar and vector quantities. "
        "Distinguish magnetic flux density B from "
        "magnetic field strength H. "
        "Preserve equations, LaTeX, SI units, "
        "variable symbols and numerical values. "
        "Do not translate official examination quotations."
    )

    return "\n".join(
        item for item in instructions if item
    )
