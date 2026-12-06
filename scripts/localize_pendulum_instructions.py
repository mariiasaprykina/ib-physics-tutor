import ast
import json
import shutil
from pathlib import Path

PATH = Path(
    "skills/instruments/pendulum_lab/instructions.py"
)

LOCALE = Path("skills/locales/en.json")

source = PATH.read_text(encoding="utf-8")
tree = ast.parse(source)

strings = set()
edits = {}

lines = source.splitlines(keepends=True)
offsets = [0]

for line in lines:
    offsets.append(
        offsets[-1] + len(line.encode("utf-8"))
    )

def position(line, column):
    return offsets[line - 1] + column

def localize(node):

    if not isinstance(node, ast.Constant):
        return

    if not isinstance(node.value, str):
        return

    if not any(c.isalpha() for c in node.value):
        return

    strings.add(node.value)

    start = position(node.lineno, node.col_offset)
    end = position(node.end_lineno, node.end_col_offset)

    original = source.encode("utf-8")[start:end].decode("utf-8")

    edits[(start, end)] = f"skill_text({original})"

methods = {
    "metric",
    "expander",
    "markdown",
    "subheader",
    "text_area",
    "button",
    "success",
    "caption",
    "info",
    "warning"
}

for node in ast.walk(tree):

    if isinstance(node, ast.Call):

        if isinstance(node.func, ast.Name):

            if node.func.id == "lab_header":
                for arg in node.args[:3]:
                    localize(arg)

            elif node.func.id == "lab_block":
                for arg in node.args[:2]:
                    localize(arg)

        elif isinstance(node.func, ast.Attribute):

            method = node.func.attr

            if method in methods and node.args:
                localize(node.args[0])

            elif method == "table" and node.args:

                if isinstance(node.args[0], ast.Dict):

                    table = node.args[0]

                    for key in table.keys:
                        localize(key)

                    for value in table.values:
                        if isinstance(value, ast.List):
                            for item in value.elts:
                                localize(item)

    elif isinstance(node, ast.Assign):

        if any(
            isinstance(target, ast.Name)
            and target.id == "questions"
            for target in node.targets
        ):

            for item in ast.walk(node.value):
                if isinstance(item, ast.Constant):
                    localize(item)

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

old = 'f"Reflection {i+1}"'
new = 'skill_text("Reflection {number}", number=i+1)'

if old in updated:
    updated = updated.replace(old, new)
    strings.add("Reflection {number}")

compile(updated, str(PATH), "exec")

dictionary = json.loads(
    LOCALE.read_text(encoding="utf-8")
)

before = len(dictionary)

for text in sorted(strings):
    dictionary.setdefault(text, text)

backup = PATH.with_suffix(".py.backup_instructions_locale")

if not backup.exists():
    shutil.copy2(PATH, backup)

PATH.write_text(updated, encoding="utf-8")

LOCALE.write_text(
    json.dumps(dictionary, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Extracted strings:", len(strings))
print("New dictionary entries:", len(dictionary) - before)
print("Localized expressions:", len(edits))
print("Instructions successfully localized")
