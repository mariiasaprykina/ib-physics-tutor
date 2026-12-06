import ast
import json
from pathlib import Path

LANGUAGES = ("en", "sk", "uk", "ru")

METHODS = {
    "success",
    "warning",
    "error",
    "info",
    "toast"
}

locales = {
    lang: json.loads(
        Path(f"skills/locales/{lang}.json")
        .read_text(encoding="utf-8")
    )
    for lang in LANGUAGES
}

report = {
    "unwrapped_messages": [],
    "missing_translations": [],
    "dynamic_messages": []
}

for root in ("skills", "pages"):

    for path in Path(root).rglob("*.py"):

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

            if not isinstance(node.func, ast.Attribute):
                continue

            if node.func.attr not in METHODS:
                continue

            if not node.args:
                continue

            argument = node.args[0]

            location = f"{path}:{node.lineno}"

            wrapped = (
                isinstance(argument, ast.Call)
                and isinstance(argument.func, ast.Name)
                and argument.func.id == "skill_text"
            )

            if wrapped and argument.args:
                argument = argument.args[0]

            if not (
                isinstance(argument, ast.Constant)
                and isinstance(argument.value, str)
            ):

                if not wrapped:
                    report["dynamic_messages"].append({
                        "location": location,
                        "expression": ast.unparse(argument)
                    })

                continue

            original = argument.value

            if not wrapped:

                report["unwrapped_messages"].append({
                    "location": location,
                    "original": original
                })

            for lang in LANGUAGES:

                translation = locales[lang].get(original)

                if (
                    not isinstance(translation, str)
                    or not translation.strip()
                    or (
                        lang != "en"
                        and translation == original
                    )
                ):

                    report["missing_translations"].append({
                        "language": lang,
                        "location": location,
                        "original": original
                    })

for category, items in report.items():
    print(category, ":", len(items))

Path("feedback_localization_review.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)
