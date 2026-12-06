import json
from pathlib import Path

FORBIDDEN = {
    "sk": {
        "centripetál": "dostredivá sila",
        "centrifugál": "odstredivá sila",
        "sila smerujúca do stredu": "dostredivá sila",
    },
    "uk": {
        "центрострем": "доцентрова сила",
        "центробіж": "відцентрова сила",
        "угловий коефіцієнт": "кутовий коефіцієнт",
        "прискорення вільного падання":
            "прискорення вільного падіння",
    },
    "ru": {},
}

total = 0
report = []

for lang, forbidden in FORBIDDEN.items():

    path = Path(f"skills/locales/{lang}.json")
    data = json.loads(path.read_text(encoding="utf-8"))

    count = 0

    for original, translation in data.items():

        if not isinstance(translation, str):
            continue

        for wrong, preferred in forbidden.items():

            if wrong.casefold() in translation.casefold():

                count += 1

                report.append(
                    f"\nLANGUAGE: {lang}\n"
                    f"EN: {original}\n"
                    f"TRANSLATION: {translation}\n"
                    f"DETECTED: {wrong}\n"
                    f"PREFERRED: {preferred}\n"
                )

    total += count

    print(lang.upper(), "Potential issues:", count)

report.append(f"\nTOTAL POTENTIAL ISSUES: {total}")

Path("physics_terminology_audit.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("TOTAL:", total)
