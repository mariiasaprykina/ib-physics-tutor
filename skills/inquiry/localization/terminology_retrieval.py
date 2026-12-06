import re

from skills.inquiry.localization.terminology import TERMINOLOGY
from skills.inquiry.localization.terminology_groups import TERM_GROUPS


STOP_WORDS = {
    "the", "a", "an", "of", "and", "in",
    "is", "what", "how", "explain", "about",
    "force", "effect", "energy", "field",
    "sila", "сила", "ефект", "эффект"
}


def normalize(text):

    words = re.findall(r"\w+", text.casefold())

    return " ".join(
        word[:-1]
        if word.isascii()
        and len(word) > 4
        and word.endswith("s")
        and not word.endswith("ss")
        else word
        for word in words
    )


def retrieve_terms(text, limit=30):

    normalized = normalize(text)
    tokens = set(normalized.split()) - STOP_WORDS

    exact = []
    partial = []

    for english, translations in TERMINOLOGY.items():

        variants = [english, *translations.values()]
        exact_score = 0
        partial_score = 0

        for variant in variants:

            phrase = normalize(variant)

            if not phrase:
                continue

            if f" {phrase} " in f" {normalized} ":

                exact_score = max(
                    exact_score,
                    len(phrase.split())
                )

                continue

            words = set(phrase.split()) - STOP_WORDS

            if not words:
                continue

            overlap = words & tokens

            if overlap:

                partial_score = max(
                    partial_score,
                    len(overlap) / len(words)
                )

        if exact_score:

            exact.append((exact_score, english))

        elif partial_score >= 0.75:

            partial.append((partial_score, english))

    ranked = exact if exact else partial

    ranked.sort(
        key=lambda item: (-item[0], item[1])
    )

    return [
        term for score, term in ranked[:limit]
    ]


def retrieve_related_terms(text, limit=30):

    direct = retrieve_terms(text, limit)
    selected = list(direct)

    ranked_groups = []

    for name, terms in TERM_GROUPS.items():

        overlap = set(direct).intersection(terms)

        if overlap:

            ranked_groups.append(
                (len(overlap), name, terms)
            )

    ranked_groups.sort(
        key=lambda item: -item[0]
    )

    for score, name, terms in ranked_groups:

        for term in terms:

            if term in TERMINOLOGY and term not in selected:

                selected.append(term)

    return selected[:limit]


def build_relevant_terminology(
    text,
    language_code,
    limit=30
):

    terms = retrieve_related_terms(text, limit)

    entries = [
        f"{term} = {TERMINOLOGY[term][language_code]}"
        for term in terms
        if language_code in TERMINOLOGY[term]
    ]

    return "\n".join(entries)
