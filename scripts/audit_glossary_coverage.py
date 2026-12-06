import json
import re
from pathlib import Path

RULES = {
    "centripetal force": {
        "sk": r"dostrediv",
        "uk": r"доцентров",
        "ru": r"центростремительн"
    },
    "centrifugal force": {
        "sk": r"odstrediv",
        "uk": r"відцентров",
        "ru": r"центробежн"
    },
    "specific heat capacity": {
        "sk": r"mern\w*\s+tepeln\w*\s+kapacit",
        "uk": r"питом\w*\s+теплоємн",
        "ru": r"удельн\w*\s+тепло[её]мк"
    },
    "measurement uncertainty": {
        "sk": r"neistot",
        "uk": r"невизначен",
        "ru": r"неопредел[её]н"
    },
    "resistivity": {
        "sk": r"mern\w*\s+(elektrick\w*\s+)?odpor",
        "uk": r"питом\w*\s+(електричн\w*\s+)?оп[іо]р",
        "ru": r"удельн\w*\s+(электрическ\w*\s+)?сопротивлен"
    },
    "magnetic flux density": {
        "sk": r"magnetick\w*\s+indukc",
        "uk": r"магнітн\w*\s+індукц",
        "ru": r"магнитн\w*\s+индукц"
    },
    "photoelectric effect": {
        "sk": r"fotoelektrick\w*\s+jav|fotoefekt",
        "uk": r"фотоелектричн\w*\s+ефект|фотоефект",
        "ru": r"фотоэлектрическ\w*\s+эффект|фотоэффект"
    },
    "work function": {
        "sk": r"výstupn\w*\s+prác",
        "uk": r"робот\w*\s+виход",
        "ru": r"работ\w*\s+выход"
    },
    "mass defect": {
        "sk": r"hmotnostn\w*\s+úbytok|hmotnostn\w*\s+defekt",
        "uk": r"дефект\w*\s+мас",
        "ru": r"дефект\w*\s+масс"
    },
    "standing wave": {
        "sk": r"stojat\w*\s+vlnen",
        "uk": r"стояч\w*\s+хвил",
        "ru": r"стояч\w*\s+волн"
    }
}

report = []

for lang in ("sk", "uk", "ru"):

    path = Path(f"skills/locales/{lang}.json")
    data = json.loads(path.read_text(encoding="utf-8"))

    count = 0

    for english, translation in data.items():

        if not isinstance(translation, str):
            continue

        for term, patterns in RULES.items():

            if not re.search(
                r"\b" + re.escape(term) + r"s?\b",
                english,
                re.IGNORECASE
            ):
                continue

            if not re.search(
                patterns[lang],
                translation,
                re.IGNORECASE
            ):

                count += 1

                report.append({
                    "language": lang,
                    "term": term,
                    "original": english,
                    "translation": translation
                })

    print(lang.upper(), "Needs review:", count)

output = Path("glossary_review.json")

output.write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Total flagged:", len(report))
print("Report:", output)
