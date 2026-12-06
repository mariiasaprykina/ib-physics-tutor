import ast
from pathlib import Path

from skills.mathematics.locale_entries import (
    MATHEMATICS_TRANSLATIONS
)

ROOT = Path("skills/mathematics")

UI_METHODS = {
    "title",
    "header",
    "subheader",
    "markdown",
    "caption",
    "button",
    "success",
    "warning",
    "error",
    "info",
    "metric",
    "radio",
    "selectbox",
    "multiselect",
    "number_input",
    "text_input",
    "checkbox",
    "expander",
}


def localize_file(path, apply=False):

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    replacements = []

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

        if func.attr not in UI_METHODS:
            continue

        if not node.args:
            continue

        arg = node.args[0]

        if not isinstance(arg, ast.Constant):
            continue

        if not isinstance(arg.value, str):
            continue

        if arg.value not in MATHEMATICS_TRANSLATIONS:
            continue

        if arg.lineno != arg.end_lineno:
            continue

        replacements.append(arg)

    if not replacements:
        return 0

    print(f"{path}: {len(replacements)} labels")

    if not apply:
        return len(replacements)

    for arg in sorted(
        replacements,
        key=lambda n: (n.lineno, n.col_offset),
        reverse=True
    ):
        index = arg.lineno - 1
        line = lines[index].encode("utf-8")

        start = arg.col_offset
        end = arg.end_col_offset

        lines[index] = (
            line[:start]
            + b"skill_text("
            + line[start:end]
            + b")"
            + line[end:]
        ).decode("utf-8")

    updated = "".join(lines)

    if "from skills.translations import skill_text" not in source:
        updated = (
            "from skills.translations import skill_text\n\n"
            + updated
        )

    compile(updated, str(path), "exec")
    path.write_text(updated, encoding="utf-8")

    return len(replacements)


if __name__ == "__main__":

    import sys

    apply = "--apply" in sys.argv
    total = 0

    for path in sorted(ROOT.rglob("*.py")):
        total += localize_file(path, apply)

    print("Total labels:", total)
    print("Mode:", "APPLIED" if apply else "PREVIEW")
