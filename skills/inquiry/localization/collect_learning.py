import json
from pathlib import Path

ROOT = Path("skills/learning/content")

OUTPUT = Path(
    "skills/inquiry/localization/locales/en.json"
)

TEXT_FIELDS = {
    "title",
    "subtitle",
    "objectives",
    "learning_objectives",
    "description",
    "content",
    "question",
    "options",
    "hint",
    "explanation",
    "answer",
    "instruction",
    "label"
}

strings = set()


def collect(value):

    if isinstance(value, str):

        if value.strip():
            strings.add(value)

    elif isinstance(value, list):

        for item in value:
            collect(item)


def scan(value):

    if isinstance(value, dict):

        if value.get("type") in (
            "formula", "svg", "image"
        ):
            return

        for key, item in value.items():

            if key in TEXT_FIELDS:
                collect(item)

            if isinstance(item, (dict, list)):
                scan(item)

    elif isinstance(value, list):

        for item in value:
            scan(item)


for path in sorted(ROOT.glob("I1.*.json")):

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    scan(data)

    print("Collected:", path.name)


catalog = json.loads(
    OUTPUT.read_text(encoding="utf-8")
)

before = len(catalog)

for text in sorted(strings):
    catalog.setdefault(text, text)

OUTPUT.write_text(
    json.dumps(
        catalog,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("New learning strings:", len(catalog) - before)
print("Total strings:", len(catalog))
