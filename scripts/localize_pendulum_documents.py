import ast
import json
import shutil
from pathlib import Path


ROOT = Path("skills/instruments/pendulum_lab")

path = ROOT / "document_export.py"

source = path.read_text(encoding="utf-8")

tree = ast.parse(source)

lines = source.splitlines(keepends=True)

offsets = [0]

for line in lines:
    offsets.append(
        offsets[-1] + len(line.encode("utf-8"))
    )

raw = source.encode("utf-8")

entries = set()
edits = {}


def wrap(node):

    if not isinstance(node, ast.Constant):
        return

    if not isinstance(node.value, str):
        return

    if not node.value.strip():
        return

    entries.add(node.value)

    start = offsets[node.lineno - 1] + node.col_offset

    end = (
        offsets[node.end_lineno - 1]
        + node.end_col_offset
    )

    edits[(start, end)] = (
        b"document_text("
        + raw[start:end]
        + b")"
    )


def wrap_list(node):

    if isinstance(node, (ast.List, ast.Tuple)):

        for item in node.elts:
            wrap(item)


for node in ast.walk(tree):

    if isinstance(node, ast.Call):

        if isinstance(node.func, ast.Name):

            name = node.func.id

            if name == "create_document" and node.args:
                wrap(node.args[0])

            elif name in ("section_title", "question"):
                if len(node.args) >= 2:
                    wrap(node.args[1])

            elif name in ("bullets", "data_table"):
                if len(node.args) >= 2:
                    wrap_list(node.args[1])

        elif isinstance(node.func, ast.Attribute):

            if node.func.attr in (
                "add_paragraph",
                "add_run"
            ) and node.args:

                wrap(node.args[0])

    elif isinstance(node, ast.Assign):

        for target in node.targets:

            if isinstance(target, ast.Name):

                if target.id in ("steps", "questions"):
                    wrap_list(node.value)


for (start, end), replacement in sorted(
    edits.items(),
    reverse=True
):

    raw = raw[:start] + replacement + raw[end:]


source = raw.decode("utf-8")


old = 'key.replace("_", " ").title()'

assert source.count(old) == 2

source = source.replace(
    old,
    "planning_label(key)",
    1
)

source = source.replace(
    old,
    "evaluation_label(key)",
    1
)


for section in ("planning", "evaluation"):

    old = (
        f'str(report["{section}"].get(key)'
        ' or "Not completed")'
    )

    new = (
        f'document_answer(report["{section}"].get(key))'
    )

    assert source.count(old) == 1

    source = source.replace(old, new)


for label in ("Independent", "Dependent", "Controlled"):

    source = source.replace(
        f'["{label}", "", ""]',
        f'[document_text("{label}"), "", ""]'
    )

    entries.add(label)


source = (
    "from .document_localization import "
    "document_text, document_answer\n"
    "from .localization import "
    "planning_label, evaluation_label\n\n"
    + source
)

entries.add("Not completed")

compile(source, str(path), "exec")

backup = path.with_suffix(".py.backup_document_locale")

if not backup.exists():
    shutil.copy2(path, backup)

path.write_text(source, encoding="utf-8")


locale = Path("skills/locales/en.json")

data = json.loads(
    locale.read_text(encoding="utf-8")
)

for entry in sorted(entries):
    data.setdefault(entry, entry)

locale.write_text(
    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Word export localized")
print("Document strings:", len(entries))
print("Updated expressions:", len(edits))
