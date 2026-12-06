import ast
import json
from pathlib import Path

ROOT = Path("skills/instruments/pendulum_lab")

LANGUAGES = ("en", "sk", "uk", "ru")

METHODS = {
    "title", "header", "subheader",
    "markdown", "caption", "write",
    "info", "warning", "error", "success",
    "button", "checkbox", "radio",
    "selectbox", "multiselect",
    "number_input", "text_input",
    "text_area", "slider", "metric",
    "expander", "download_button",
    "form_submit_button", "tabs"
}

locales = {
    lang: json.loads(
        Path(f"skills/locales/{lang}.json")
        .read_text(encoding="utf-8")
    )
    for lang in LANGUAGES
}

report = {
    "unwrapped": [],
    "missing": [],
    "dynamic": []
}

def inspect_text(node, location):

    wrapped = (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {
            "skill_text", "document_text"
        }
    )

    if wrapped and node.args:
        node = node.args[0]

    if isinstance(node, (ast.List, ast.Tuple)):

        for item in node.elts:
            inspect_text(item, location)

        return

    if not (
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
    ):

        if not wrapped:
            report["dynamic"].append({
                "location": location,
                "expression": ast.unparse(node)
            })

        return

    original = node.value

    if not any(c.isalpha() for c in original):
        return

    if not wrapped:

        report["unwrapped"].append({
            "location": location,
            "original": original
        })

    for lang in LANGUAGES:

        value = locales[lang].get(original)

        if (
            not isinstance(value, str)
            or not value.strip()
            or (lang != "en" and value == original)
        ):

            report["missing"].append({
                "language": lang,
                "location": location,
                "original": original
            })


for path in ROOT.rglob("*.py"):

    if "backup" in str(path):
        continue

    tree = ast.parse(
        path.read_text(encoding="utf-8")
    )

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Attribute):
            continue

        if node.func.attr not in METHODS:
            continue

        location = f"{path}:{node.lineno}"

        if node.args:
            inspect_text(node.args[0], location)

        for kw in node.keywords:

            if kw.arg in {
                "label", "help", "placeholder"
            }:

                inspect_text(kw.value, location)


for category, items in report.items():
    print(category.upper(), len(items))

Path("pendulum_localization_review.json").write_text(
    json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ) + "\n",
    encoding="utf-8"
)
