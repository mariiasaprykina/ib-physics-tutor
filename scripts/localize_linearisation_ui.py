import ast
import json
import shutil
from pathlib import Path

FILES = [
    "skills/mathematics/linearisation.py",
    "skills/mathematics/practice_renderer.py",
    "skills/mathematics/assessment/renderer.py",
    "skills/mathematics/assessment/result_renderer.py",
    "skills/mathematics/assessment/feedback_renderer.py",
]

METHODS = {
    "subheader", "header", "title",
    "markdown", "caption", "write",
    "info", "warning", "error", "success",
    "button", "radio", "selectbox",
    "multiselect", "number_input",
    "expander", "metric",
}

locale_path = Path("skills/locales/en.json")

locale = json.loads(
    locale_path.read_text(encoding="utf-8")
)

before = len(locale)

for filename in FILES:

    path = Path(filename)
    source = path.read_bytes()
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)

    offsets = [0]

    for line in lines:
        offsets.append(offsets[-1] + len(line))

    edits = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Attribute):
            continue

        if node.func.attr not in METHODS:
            continue

        if not node.args:
            continue

        arg = node.args[0]

        if not isinstance(arg, ast.Constant):
            continue

        if not isinstance(arg.value, str):
            continue

        text = arg.value

        if not any(c.isalpha() for c in text):
            continue

        locale.setdefault(text, text)

        start = offsets[arg.lineno - 1] + arg.col_offset
        end = offsets[arg.end_lineno - 1] + arg.end_col_offset

        replacement = (
            b"skill_text(" + source[start:end] + b")"
        )

        edits.append((start, end, replacement))

    if not edits:
        continue

    for start, end, replacement in sorted(
        edits, reverse=True
    ):
        source = (
            source[:start]
            + replacement
            + source[end:]
        )

    if b"from skills.translations import skill_text" not in source:

        source = (
            b"from skills.translations import skill_text\n\n"
            + source
        )

    compile(source, filename, "exec")

    backup = path.with_suffix(
        ".py.backup_linearisation_ui"
    )

    if not backup.exists():
        shutil.copy2(path, backup)

    path.write_bytes(source)

    print(filename, ":", len(edits), "localized")

locale_path.write_text(
    json.dumps(locale, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("New dictionary entries:", len(locale) - before)
