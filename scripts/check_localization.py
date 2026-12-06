import json
from pathlib import Path

from skills.inquiry.localization.validation import (
    validate_translation
)

ROOT = Path("skills/locales")

source = json.loads(
    (ROOT / "en.json").read_text(encoding="utf-8")
)

print("=" * 75)
print("IB PHYSICS AI TUTOR — LOCALIZATION REPORT")
print("=" * 75)
print("Source strings:", len(source))
print()

for path in sorted(ROOT.glob("*.json")):

    if path.stem == "en":
        continue

    target = json.loads(
        path.read_text(encoding="utf-8")
    )

    missing = []
    invalid = []
    identical = []
    valid = []

    for key in source:

        value = target.get(key)

        if not isinstance(value, str) or not value.strip():
            missing.append(key)
            continue

        errors = validate_translation(key, value)

        if errors:
            invalid.append((key, errors))
            continue

        valid.append(key)

        if key == value:
            identical.append(key)

    coverage = len(valid) / len(source) * 100

    print(
        f"{path.stem.upper():4} | "
        f"{coverage:6.1f}% | "
        f"Valid: {len(valid):4} | "
        f"Missing: {len(missing):4} | "
        f"Invalid: {len(invalid):3} | "
        f"Identical: {len(identical):3}"
    )

    for key, errors in invalid[:3]:
        print("     ", key[:80], errors)

print("=" * 75)
