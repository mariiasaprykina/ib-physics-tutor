import json
from pathlib import Path

CONTENT = Path("skills/learning/content")
LOCALES = Path("skills/locales")

LANGUAGES = ("en", "sk", "uk", "ru")

TEXT_FIELDS = {
    "title",
    "subtitle",
    "description",
    "caption",
    "question",
    "hint",
    "explanation",
    "answer",
    "label",
    "objectives",
    "options",
    "content",
}

NON_TEXT_TYPES = {
    "formula",
    "svg",
    "image",
}

def collect_text(node, field=None):

    if isinstance(node, dict):

        for key, value in node.items():

            if key == "sources":
                continue

            if (
                key == "content"
                and node.get("type") in NON_TEXT_TYPES
            ):
                continue

            yield from collect_text(value, key)

    elif isinstance(node, list):

        for value in node:
            yield from collect_text(value, field)

    elif isinstance(node, str):

        if field in TEXT_FIELDS and node.strip():
            yield node


dictionaries = {
    lang: json.loads(
        (LOCALES / f"{lang}.json").read_text(
            encoding="utf-8"
        )
    )
    for lang in LANGUAGES
}

all_texts = set()

for path in sorted(CONTENT.rglob("*.json")):

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    texts = set(collect_text(data))

    all_texts.update(texts)

    print(f"\n===== {path.stem} =====")
    print("Text entries:", len(texts))

    for lang in LANGUAGES:

        missing = [
            text for text in texts
            if not dictionaries[lang].get(text)
        ]

        print(
            f"{lang.upper()}: "
            f"{len(missing)} missing"
        )

print("\n========== TOTAL ==========")

print("Unique learning texts:", len(all_texts))

for lang in LANGUAGES:

    missing = sorted(
        text for text in all_texts
        if not dictionaries[lang].get(text)
    )

    print(f"\n{lang.upper()}: {len(missing)} missing")

    for text in missing[:15]:
        print(" -", text[:150])

    output = Path(
        f"/tmp/missing_learning_{lang}.json"
    )

    output.write_text(
        json.dumps(
            missing,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )
