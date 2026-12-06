import ast
from pathlib import Path

METHODS = {
    "title",
    "header",
    "subheader",
    "markdown",
    "caption",
    "write",
    "button",
    "selectbox",
    "multiselect",
    "radio",
    "checkbox",
    "slider",
    "number_input",
    "text_input",
    "text_area",
    "chat_input",
    "metric",
    "expander",
    "tabs",
    "success",
    "warning",
    "error",
    "info",
    "download_button",
}

files = [Path("app.py")]
files.extend(sorted(Path("pages").glob("*.py")))

total = 0

for path in files:

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    findings = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Attribute):
            continue

        method = node.func.attr

        if method not in METHODS:
            continue

        if not node.args:
            continue

        arg = node.args[0]

        values = []

        if isinstance(arg, ast.Constant):
            values.append(arg.value)

        elif isinstance(arg, (ast.List, ast.Tuple)):
            values.extend(
                item.value
                for item in arg.elts
                if isinstance(item, ast.Constant)
            )

        for value in values:

            if not isinstance(value, str):
                continue

            if not value.strip():
                continue

            if not any(c.isalpha() for c in value):
                continue

            findings.append((
                node.lineno,
                method,
                value
            ))

    print("\n" + "=" * 70)
    print(path)
    print("Potential untranslated strings:", len(findings))
    print("=" * 70)

    for line, method, value in sorted(findings):
        preview = value.replace("\n", " ")[:150]
        print(f"{line:4} | {method:15} | {preview}")

    total += len(findings)

print("\nTOTAL:", total)
