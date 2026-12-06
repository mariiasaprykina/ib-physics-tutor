import ast
import json
import shutil
from pathlib import Path

METHODS = {
    "success",
    "warning",
    "error",
    "info",
    "toast"
}

locale_path = Path("skills/locales/en.json")

locale = json.loads(
    locale_path.read_text(encoding="utf-8")
)

total = 0
before = len(locale)

for root in ("skills", "pages"):

    for path in Path(root).rglob("*.py"):

        if "backup" in str(path):
            continue

        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)

        lines = source.encode("utf-8").splitlines(
            keepends=True
        )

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

            if not isinstance(node.func.value, ast.Name):
                continue

            if node.func.value.id != "st":
                continue

            if not node.args:
                continue

            arg = node.args[0]

            if not isinstance(arg, ast.Constant):
                continue

            if not isinstance(arg.value, str):
                continue

            if not any(c.isalpha() for c in arg.value):
                continue

            start = offsets[arg.lineno - 1] + arg.col_offset
            end = offsets[arg.end_lineno - 1] + arg.end_col_offset

            edits.append((start, end))

            locale.setdefault(arg.value, arg.value)

        if not edits:
            continue

        raw = source.encode("utf-8")

        for start, end in sorted(edits, reverse=True):

            raw = (
                raw[:start]
                + b"skill_text("
                + raw[start:end]
                + b")"
                + raw[end:]
            )

        updated = raw.decode("utf-8")

        if "from skills.translations import skill_text" not in source:

            insert_line = 0

            for node in tree.body:

                if (
                    isinstance(node, ast.Expr)
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                    and node is tree.body[0]
                ):
                    insert_line = node.end_lineno
                    continue

                if (
                    isinstance(node, ast.ImportFrom)
                    and node.module == "__future__"
                ):
                    insert_line = node.end_lineno
                    continue

                break

            parts = updated.splitlines(keepends=True)

            parts.insert(
                insert_line,
                "from skills.translations import skill_text\n"
            )

            updated = "".join(parts)

        compile(updated, str(path), "exec")

        shutil.copy2(
            path,
            path.with_suffix(".py.backup_feedback_locale")
        )

        path.write_text(updated, encoding="utf-8")

        total += len(edits)

        print(path, "Updated:", len(edits))

shutil.copy2(
    locale_path,
    locale_path.with_suffix(".json.backup_feedback")
)

locale_path.write_text(
    json.dumps(locale, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("\nTotal updated messages:", total)
print("New English entries:", len(locale) - before)
