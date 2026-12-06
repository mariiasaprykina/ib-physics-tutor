import ast
from pathlib import Path

files = [
    "skills/mathematics/linearisation.py",
    "skills/mathematics/practice_renderer.py",
    "skills/mathematics/assessment/renderer.py",
]

for filename in files:

    path = Path(filename)
    source = path.read_bytes()
    tree = ast.parse(source)

    offsets = [0]

    for line in source.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))

    edits = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Attribute):
            continue

        if node.func.attr not in {
            "radio", "selectbox", "multiselect"
        }:
            continue

        if len(node.args) < 2:
            continue

        if any(
            kw.arg == "format_func"
            for kw in node.keywords
        ):
            continue

        options = node.args[1]

        expression = ast.unparse(options)

        allowed = {
            "task['variable_options']",
            "list(TRANSFORMS)",
            "options",
            "get_example_names()",
        }

        if expression not in allowed:
            continue

        end = (
            offsets[options.end_lineno - 1]
            + options.end_col_offset
        )

        edits.append(
            (end, b", format_func=skill_text")
        )

    for position, replacement in sorted(
        edits, reverse=True
    ):
        source = (
            source[:position]
            + replacement
            + source[position:]
        )

    compile(source, filename, "exec")

    path.write_bytes(source)

    print(filename, ":", len(edits), "widgets localized")
