import ast
import json
import shutil
from pathlib import Path

root = Path("skills/mathematics")
locale_path = Path("skills/locales/en.json")

locale = json.loads(
    locale_path.read_text(encoding="utf-8")
)

before = len(locale)

files = [
    "gradient_units_renderer.py",
    "intercept_renderer.py",
]

methods = {
    "markdown", "caption", "warning",
    "button", "metric", "info",
}

for filename in files:

    path = root / filename
    source = path.read_bytes()
    tree = ast.parse(source)

    offsets = [0]

    for line in source.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))

    edits = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        arg = None

        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "st"
            and node.func.attr in methods
            and node.args
        ):
            arg = node.args[0]

        elif isinstance(node.func, ast.Name):

            if node.func.id == "math_radio" and node.args:
                arg = node.args[0]

            elif (
                node.func.id == "render_tracked_hint"
                and len(node.args) >= 3
            ):
                hint = node.args[2]

                if isinstance(hint, ast.Constant):
                    if isinstance(hint.value, str):
                        locale.setdefault(hint.value, hint.value)

        if not isinstance(arg, ast.Constant):
            continue

        if not isinstance(arg.value, str):
            continue

        locale.setdefault(arg.value, arg.value)

        start = offsets[arg.lineno - 1] + arg.col_offset
        end = offsets[arg.end_lineno - 1] + arg.end_col_offset

        edits.append((
            start,
            end,
            b"skill_text(" + source[start:end] + b")"
        ))

    for start, end, replacement in sorted(edits, reverse=True):

        source = (
            source[:start]
            + replacement
            + source[end:]
        )

    source = source.decode("utf-8")

    if "from skills.translations import skill_text" not in source:
        source = (
            "from skills.translations import skill_text\n\n"
            + source
        )

    replacements = {
        "st.write(pair[0])":
            "st.write(skill_text(pair[0]))",

        "st.write(pair[1])":
            "st.write(skill_text(pair[1]))",

        'question["question"],':
            'skill_text(question["question"]),',

        'format_func=lambda i: question["options"][i],':
            'format_func=lambda i: skill_text(question["options"][i]),',
    }

    for old, new in replacements.items():
        source = source.replace(old, new)

    if filename == "intercept_renderer.py":

        import_line = (
            "from skills.data_analysis.graph_localization "
            "import localize_figure"
        )

        if import_line not in source:
            source = import_line + "\n" + source

        source = source.replace(
            "st.plotly_chart(\n        figure,",
            "st.plotly_chart(\n        localize_figure(figure),"
        )

    compile(source, str(path), "exec")

    backup = path.with_suffix(".py.backup_final_practice")

    if not backup.exists():
        shutil.copy2(path, backup)

    path.write_text(source, encoding="utf-8")

    print(filename, "localized")


path = root / "hints.py"
source = path.read_text(encoding="utf-8")

if "st.info(content)" in source:

    shutil.copy2(
        path,
        path.with_suffix(".py.backup_hint_locale")
    )

    source = source.replace(
        "st.info(content)",
        "st.info(skill_text(content))"
    )

    compile(source, str(path), "exec")
    path.write_text(source, encoding="utf-8")

    print("Hint localization enabled")


locale_path.write_text(
    json.dumps(locale, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("New dictionary entries:", len(locale) - before)
