import ast
import json
import shutil

from pathlib import Path


path = Path(
    "skills/instruments/shared/graph_document.py"
)

locale_path = Path("skills/locales/en.json")

source = path.read_text(encoding="utf-8")

tree = ast.parse(source)

lines = source.splitlines(keepends=True)

offsets = [0]

for line in lines:
    offsets.append(
        offsets[-1] + len(line.encode("utf-8"))
    )

changes = []
strings = set()


def wrap(node):

    if not isinstance(node, ast.Constant):
        return

    if not isinstance(node.value, str):
        return

    if not node.value.strip():
        return

    if node.value in ("X", "Y", "R²"):
        return

    start = offsets[node.lineno - 1] + node.col_offset

    end = (
        offsets[node.end_lineno - 1]
        + node.end_col_offset
    )

    strings.add(node.value)

    changes.append((
        start,
        end,
        f"skill_text({node.value!r})"
    ))


for node in ast.walk(tree):

    if not isinstance(node, ast.Call):
        continue

    if isinstance(node.func, ast.Attribute):

        if node.func.attr in (
            "add_heading",
            "add_paragraph"
        ) and node.args:

            wrap(node.args[0])

    elif isinstance(node.func, ast.Name):

        if node.func.id == "insert_graph":

            if len(node.args) >= 3:
                wrap(node.args[2])

        if node.func.id == "data_table":

            if len(node.args) >= 2:

                headers = node.args[1]

                if isinstance(headers, ast.List):

                    for item in headers.elts:
                        wrap(item)

            if len(node.args) >= 3:

                rows = node.args[2]

                if isinstance(rows, ast.List):

                    for row in rows.elts:

                        if isinstance(row, ast.List):

                            if row.elts:
                                wrap(row.elts[0])


for node in ast.walk(tree):

    if not isinstance(node, ast.Assign):
        continue

    if not any(
        isinstance(target, ast.Name)
        and target.id == "fields"
        for target in node.targets
    ):
        continue

    if isinstance(node.value, ast.List):

        for item in node.value.elts:

            if isinstance(item, ast.Tuple):
                wrap(item.elts[1])


raw = source.encode("utf-8")

for start, end, replacement in sorted(
    set(changes),
    reverse=True
):

    raw = (
        raw[:start]
        + replacement.encode("utf-8")
        + raw[end:]
    )

result = raw.decode("utf-8")

result = (
    "from skills.translations import skill_text\n\n"
    + result
)

result = result.replace(
    'f"Uncertainty in {x}"',
    'skill_text("Uncertainty in {symbol}", symbol=x)'
)

result = result.replace(
    'f"Uncertainty in {y}"',
    'skill_text("Uncertainty in {symbol}", symbol=y)'
)

result = result.replace(
    'analysis.get(key) or "Not completed"',
    'analysis.get(key) or skill_text("Not completed")'
)

strings.update([
    "Uncertainty in {symbol}",
    "Not completed"
])

compile(result, str(path), "exec")

shutil.copy2(
    path,
    path.with_suffix(".py.backup_graph_locale")
)

locale = json.loads(
    locale_path.read_text(encoding="utf-8")
)

for text in strings:
    locale.setdefault(text, text)

path.write_text(result, encoding="utf-8")

locale_path.write_text(
    json.dumps(
        locale,
        ensure_ascii=False,
        indent=2
    ) + "\n",
    encoding="utf-8"
)

print("Graph document localized")
print("Registered strings:", len(strings))
