import ast
from pathlib import Path
from collections import Counter

ROOTS = [
    Path("pages"),
    Path("skills"),
    Path("app.py"),
]

UI_METHODS = {
    "title",
    "header",
    "subheader",
    "caption",
    "markdown",
    "write",
    "info",
    "warning",
    "error",
    "success",
    "button",
    "checkbox",
    "radio",
    "selectbox",
    "multiselect",
    "text_input",
    "text_area",
    "number_input",
    "slider",
    "expander",
    "metric",
    "download_button",
    "form_submit_button",
    "spinner",
    "tabs",
}

UI_KEYWORDS = {
    "label",
    "help",
    "placeholder",
    "caption",
}

def get_files():

    for root in ROOTS:

        paths = (
            [root] if root.is_file()
            else root.rglob("*.py")
        )

        for path in paths:

            if any(
                "backup" in part
                or part in {
                    "__pycache__",
                    "tests",
                    "localization",
                }
                for part in path.parts
            ):
                continue

            yield path


def is_text(value):

    return (
        isinstance(value, str)
        and len(value.strip()) > 1
        and any(c.isalpha() for c in value)
    )


def inspect_value(node):

    if isinstance(node, ast.Constant):

        if is_text(node.value):
            yield node.value

    elif isinstance(node, (ast.List, ast.Tuple)):

        for item in node.elts:
            yield from inspect_value(item)


results = []

for path in sorted(set(get_files())):

    try:
        tree = ast.parse(
            path.read_text(encoding="utf-8")
        )

    except SyntaxError:
        print("SYNTAX ERROR:", path)
        continue

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        func = node.func

        if not isinstance(func, ast.Attribute):
            continue

        if func.attr not in UI_METHODS:
            continue

        if node.args:

            for text in inspect_value(node.args[0]):

                results.append(
                    (str(path), node.lineno,
                     func.attr, text)
                )

        for kw in node.keywords:

            if kw.arg in UI_KEYWORDS:

                for text in inspect_value(kw.value):

                    results.append(
                        (str(path), node.lineno,
                         kw.arg, text)
                    )


results.sort()

counts = Counter(
    filename for filename, _, _, _ in results
)

print("\n========== MODULE SUMMARY ==========")

for filename, count in counts.most_common():
    print(f"{count:4d} | {filename}")

print("\nTOTAL CANDIDATES:", len(results))

output = Path("interface_localization_audit.txt")

with output.open("w", encoding="utf-8") as file:

    for filename, line, method, text in results:

        file.write(
            f"{filename}:{line} [{method}]\n"
            f"{text}\n\n"
        )

print("Detailed report:", output)
