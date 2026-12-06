import ast
import json
from pathlib import Path

LANGUAGES = ("en", "sk", "uk", "ru")

locales = {
    lang: json.loads(
        Path(f"skills/locales/{lang}.json")
        .read_text(encoding="utf-8")
    )
    for lang in LANGUAGES
}

hints = {}
dynamic = []

for path in Path("skills").rglob("*.py"):

    if "backup" in str(path):
        continue

    try:
        tree = ast.parse(
            path.read_text(encoding="utf-8")
        )
    except SyntaxError:
        print("Cannot parse:", path)
        continue

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        name = getattr(
            node.func,
            "id",
            getattr(node.func, "attr", "")
        )

        if name != "render_tracked_hint":
            continue

        location = f"{path}:{node.lineno}"

        content = (
            node.args[2]
            if len(node.args) >= 3
            else next(
                (
                    kw.value
                    for kw in node.keywords
                    if kw.arg == "content"
                ),
                None
            )
        )

        if (
            isinstance(content, ast.Constant)
            and isinstance(content.value, str)
        ):

            hints.setdefault(
                content.value, []
            ).append(location)

        else:

            dynamic.append(location)

report = []

for hint, locations in hints.items():

    for lang in LANGUAGES:

        value = locales[lang].get(hint)

        if (
            not isinstance(value, str)
            or not value.strip()
            or (lang != "en" and value == hint)
        ):

            report.append({
                "language": lang,
                "original": hint,
                "locations": locations
            })

print("Unique static hints:", len(hints))
print("Dynamic hint calls:", len(dynamic))

for lang in LANGUAGES:

    count = sum(
        item["language"] == lang
        for item in report
    )

    print(lang.upper(), "Needs review:", count)

Path("hint_localization_review.json").write_text(
    json.dumps(
        {
            "missing_or_untranslated": report,
            "dynamic_calls": dynamic
        },
        ensure_ascii=False,
        indent=2
    ) + "\n",
    encoding="utf-8"
)

print("Total issues:", len(report))
