import ast
import json
import shutil
from pathlib import Path

ROOT = Path("skills/instruments/pendulum_lab")
LOCALE = Path("skills/locales/en.json")

FILES = [
    "concept_check.py",
    "planning.py",
    "evaluation.py",
    "experiment_guide.py",
    "data_analysis.py",
    "planning_feedback.py",
    "report.py",
]

METHODS = {
    "title", "header", "subheader",
    "caption", "markdown", "write",
    "info", "warning", "error", "success",
    "button", "radio", "selectbox",
    "expander", "metric", "download_button",
    "form_submit_button", "spinner",
}

strings = set()
updates = {}

for filename in FILES:

    path = ROOT / filename
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    lines = source.splitlines(keepends=True)
    offsets = [0]

    for line in lines:
        offsets.append(
            offsets[-1] + len(line.encode("utf-8"))
        )

    edits = {}

    def position(line, column):
        return offsets[line - 1] + column

    def collect(node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                if any(c.isalpha() for c in node.value):
                    strings.add(node.value)

    def wrap(node):

        if not isinstance(node, ast.Constant):
            return

        if not isinstance(node.value, str):
            return

        if not any(c.isalpha() for c in node.value):
            return

        collect(node)

        start = position(node.lineno, node.col_offset)
        end = position(node.end_lineno, node.end_col_offset)

        original = source.encode("utf-8")[start:end].decode("utf-8")

        edits[(start, end)] = f"skill_text({original})"

    for node in ast.walk(tree):

        if isinstance(node, ast.Call):

            if isinstance(node.func, ast.Name):

                if node.func.id == "lab_header":
                    for arg in node.args[:3]:
                        wrap(arg)

                elif node.func.id == "lab_block":
                    for arg in node.args[:2]:
                        wrap(arg)

            elif isinstance(node.func, ast.Attribute):

                method = node.func.attr

                if method in METHODS and node.args:
                    wrap(node.args[0])

                if method == "tabs" and node.args:
                    if isinstance(node.args[0], ast.List):
                        for item in node.args[0].elts:
                            wrap(item)

                if method in {"radio", "selectbox"}:

                    if len(node.args) < 2:
                        continue

                    options = node.args[1]

                    if not isinstance(options, ast.List):
                        continue

                    if not all(
                        isinstance(item, ast.Constant)
                        and isinstance(item.value, str)
                        for item in options.elts
                    ):
                        continue

                    for item in options.elts:
                        collect(item)

                    if not any(
                        kw.arg == "format_func"
                        for kw in node.keywords
                    ):

                        end = position(
                            options.end_lineno,
                            options.end_col_offset
                        )

                        edits[(end, end)] = (
                            ", format_func=skill_text"
                        )

        elif isinstance(node, ast.Assign):

            names = [
                target.id
                for target in node.targets
                if isinstance(target, ast.Name)
            ]

            if "QUESTIONS" in names:

                for item in node.value.elts:

                    question, options, correct, explanation = item.elts

                    collect(question)
                    collect(explanation)

                    for option in options.elts:
                        collect(option)

            elif any(
                name in names
                for name in ("FIELDS", "EVALUATION_FIELDS")
            ):

                for item in node.value.elts:
                    for field in item.elts[1:]:
                        collect(field)

            elif "steps" in names:

                if isinstance(node.value, ast.List):
                    for item in node.value.elts:
                        collect(item)

    updated = source.encode("utf-8")

    for (start, end), replacement in sorted(
        edits.items(), reverse=True
    ):
        updated = (
            updated[:start]
            + replacement.encode("utf-8")
            + updated[end:]
        )

    updated = updated.decode("utf-8")

    if "from skills.translations import skill_text" not in updated:
        updated = (
            "from skills.translations import skill_text\n\n"
            + updated
        )

    compile(updated, str(path), "exec")
    updates[path] = updated

    print(filename, "UI changes:", len(edits))

dictionary = json.loads(
    LOCALE.read_text(encoding="utf-8")
)

before = len(dictionary)

for text in sorted(strings):
    dictionary.setdefault(text, text)

for path, updated in updates.items():

    backup = path.with_suffix(".py.backup_full_locale")

    if not backup.exists():
        shutil.copy2(path, backup)

    path.write_text(updated, encoding="utf-8")

LOCALE.write_text(
    json.dumps(dictionary, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Collected strings:", len(strings))
print("New dictionary entries:", len(dictionary) - before)
print("Completed")
