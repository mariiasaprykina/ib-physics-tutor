import json
import re
from pathlib import Path
from collections import Counter

from skills.inquiry.localization.si_notation import SI_UNITS


ROOT = Path("skills/locales")

LANGUAGES = ("sk", "uk", "ru")

PATTERN = re.compile(r"\(([^()]*)\)")


def load_locale(language):

    return json.loads(
        (ROOT / f"{language}.json").read_text(
            encoding="utf-8"
        )
    )


def audit_language(language):

    english = load_locale("en")
    translated = load_locale(language)

    issues = []

    for key, original in english.items():

        translation = translated.get(key)

        if not isinstance(translation, str):
            continue

        original_units = Counter(
            PATTERN.findall(original)
        )

        for unit in PATTERN.findall(translation):

            if unit not in SI_UNITS:
                continue

            expected = SI_UNITS[unit]

            if expected not in original_units:
                continue

            issues.append({
                "key": key,
                "translation": translation,
                "found": unit,
                "expected": expected
            })

    return issues


def main():

    total = 0

    for language in LANGUAGES:

        issues = audit_language(language)

        total += len(issues)

        print("\n" + "=" * 60)
        print(language.upper())
        print("Potential SI issues:", len(issues))

        for issue in issues:

            print("\nSOURCE:", issue["key"])
            print("TRANSLATION:", issue["translation"])
            print(
                "UNIT:",
                issue["found"],
                "->",
                issue["expected"]
            )

    print("\n" + "=" * 60)
    print("TOTAL POTENTIAL ISSUES:", total)


if __name__ == "__main__":
    main()
