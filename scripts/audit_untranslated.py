import json
from pathlib import Path

root = Path("skills/locales")

english = json.loads(
    (root / "en.json").read_text(encoding="utf-8")
)

for lang in ("sk", "uk", "ru"):

    data = json.loads(
        (root / f"{lang}.json").read_text(
            encoding="utf-8"
        )
    )

    missing = []
    unchanged = []

    for key, original in english.items():

        translated = data.get(key)

        if not translated:
            missing.append(key)

        elif translated.strip() == original.strip():
            unchanged.append(key)

    print(f"\n========== {lang.upper()} ==========")
    print("Missing:", len(missing))
    print("Identical to English:", len(unchanged))

    for key in unchanged:
        print(" -", key[:200])

    Path(
        f"/tmp/unchanged_{lang}.json"
    ).write_text(
        json.dumps(
            unchanged,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )
