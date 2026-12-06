import ast
import json
import shutil
from pathlib import Path

FILES = [
    Path("skills/learning/components/linearisation.py"),
    Path("skills/learning/components/linearisation_uncertainty.py"),
    Path("skills/learning/components/linearisation_error_bars.py"),
    Path("skills/data_analysis/renderer.py"),
]

METHODS = {
    "markdown", "caption", "write",
    "success", "warning", "error", "info",
    "title", "header", "subheader", "metric",
    "expander", "button", "slider",
    "selectbox", "radio", "checkbox",
}

WIDGETS = {
    "button", "slider", "selectbox",
    "radio", "checkbox",
}

collected = set()

for path in FILES:

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    raw = source.encode("utf-8")
    lines = raw.splitlines(keepends=True)

    offsets = [0]

    for line in lines:
        offsets.append(offsets[-1] + len(line))

    edits = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        func = node.func

        if not isinstance(func, ast.Attribute):
            continue

        if not isinstance(func.value, ast.Name):
            continue

        if func.value.id != "st":
            continue

        method = func.attr

        if method not in METHODS:
            continue

        if not node.args:
            continue

        keywords = {
            kw.arg: kw for kw in node.keywords
        }

        if method in WIDGETS and "key" not in keywords:
            continue

        arg = node.args[0]

        if isinstance(arg, ast.Constant):
            if isinstance(arg.value, str) and arg.value.strip():

                collected.add(arg.value)

                start = offsets[arg.lineno - 1] + arg.col_offset
                end = offsets[arg.end_lineno - 1] + arg.end_col_offset

                edits.append((
                    start,
                    end,
                    b"skill_text(" + raw[start:end] + b")"
                ))

        if method in ("selectbox", "radio"):

            if "format_func" not in keywords and "key" in keywords:

                kw = keywords["key"]

                position = (
                    offsets[kw.lineno - 1]
                    + kw.col_offset
                )

                edits.append((
                    position,
                    position,
                    b"format_func=skill_text, "
                ))

            if len(node.args) > 1:

                options = node.args[1]

                if isinstance(options, (ast.List, ast.Tuple)):

                    for option in options.elts:

                        if isinstance(option, ast.Constant):
                            if isinstance(option.value, str):
                                collected.add(option.value)

    for start, end, value in sorted(edits, reverse=True):
        raw = raw[:start] + value + raw[end:]

    updated = raw.decode("utf-8")

    if edits:

        if "from skills.translations import skill_text" not in updated:
            updated = (
                "from skills.translations import skill_text\n"
                + updated
            )

        compile(updated, str(path), "exec")

        backup = path.with_suffix(".py.backup_locale")

        if not backup.exists():
            shutil.copy2(path, backup)

        path.write_text(updated, encoding="utf-8")

    print(path, "Edits:", len(edits))

path = Path("skills/locales/en.json")

dictionary = json.loads(
    path.read_text(encoding="utf-8")
)

before = len(dictionary)

for text in sorted(collected):
    dictionary.setdefault(text, text)

path.write_text(
    json.dumps(dictionary, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("New dictionary entries:", len(dictionary) - before)
