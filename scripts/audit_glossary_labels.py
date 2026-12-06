import json
from pathlib import Path

from skills.inquiry.localization.terminology import TERMINOLOGY

report = []

for lang in ("sk", "uk", "ru"):

    path = Path(f"skills/locales/{lang}.json")
    data = json.loads(path.read_text(encoding="utf-8"))

    checked = 0
    flagged = 0

    for english, translations in TERMINOLOGY.items():

        if english not in data:
            continue

        actual = data[english]

        if not isinstance(actual, str):
            continue

        expected = translations[lang]

        checked += 1

        if actual.strip().casefold() != expected.strip().casefold():

            flagged += 1

            report.append({
                "language": lang,
                "english": english,
                "current": actual,
                "preferred": expected
            })

    print(
        lang.upper(),
        "Checked:", checked,
        "Different:", flagged
    )

Path("glossary_labels_review.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Total differences:", len(report))
