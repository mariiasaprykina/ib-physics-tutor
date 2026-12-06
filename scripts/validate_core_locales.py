import json
from pathlib import Path

from skills.inquiry.localization.validation import (
    validate_translation
)

ROOT = Path("skills/locales")
LANGUAGES = ("en", "sk", "uk", "ru")

source = json.loads(
    (ROOT / "en.json").read_text(encoding="utf-8")
)

all_valid = True

for language in LANGUAGES:

    dictionary = json.loads(
        (ROOT / f"{language}.json").read_text(
            encoding="utf-8"
        )
    )

    missing = []
    invalid = []
    identical = []

    for key, original in source.items():

        translated = dictionary.get(key)

        if not isinstance(translated, str) or not translated.strip():
            missing.append(key)
            continue

        errors = validate_translation(original, translated)

        if errors:
            invalid.append((key, errors))

        if language != "en" and original == translated:
            identical.append(key)

    valid = len(source) - len(missing) - len(invalid)

    coverage = (
        100 * valid / len(source)
        if source else 100
    )

    print(f"\n{language.upper()}")
    print(f"Valid coverage: {coverage:.2f}%")
    print(f"Valid: {valid}/{len(source)}")
    print(f"Missing: {len(missing)}")
    print(f"Invalid: {len(invalid)}")
    print(f"Identical to English: {len(identical)}")

    for key in missing:
        print("MISSING:", key)

    for key, errors in invalid:
        print("INVALID:", key, errors)

    for key in identical:
        print("REVIEW:", key)

    if missing or invalid:
        all_valid = False

print("\n" + "=" * 50)

if all_valid:
    print("CORE LOCALES: VALID")
else:
    print("CORE LOCALES: NEED REVIEW")

raise SystemExit(0 if all_valid else 1)
