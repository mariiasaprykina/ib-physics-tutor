import json
from pathlib import Path

ROOT = Path("skills/inquiry")

OUTPUT = (
    ROOT / "localization" / "locales" / "en.json"
)

TEXT_FIELDS = {
    "title",
    "description",
    "student_context",
    "student_task",
    "research_question",
    "explanation",
    "instruction",
    "instructions",
    "available_variables",
    "available_equipment",
    "model_constraints",
    "assessment_rules",
    "descriptors",
    "variables",
    "independent",
    "dependent",
    "controlled"
}

strings = set()


def collect(value):

    if isinstance(value, str):

        if value.strip():
            strings.add(value)

    elif isinstance(value, list):

        for item in value:
            collect(item)

    elif isinstance(value, dict):

        for item in value.values():
            collect(item)


def scan(value):

    if isinstance(value, dict):

        for key, item in value.items():

            if key in TEXT_FIELDS:
                collect(item)
            else:
                scan(item)

    elif isinstance(value, list):

        for item in value:
            scan(item)


folders = [
    ROOT / "assessment" / "scenarios",
    ROOT / "assessment" / "rubrics",
    ROOT / "exercises"
]

for folder in folders:

    for path in folder.rglob("*.json"):

        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        scan(data)

        print("Collected:", path.name)


catalog = json.loads(
    OUTPUT.read_text(encoding="utf-8")
) if OUTPUT.exists() else {}

previous_count = len(catalog)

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

print("New content strings:", len(catalog) - previous_count)
print("Total translation strings:", len(catalog))
