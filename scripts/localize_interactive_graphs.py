import ast
import shutil
from pathlib import Path

FILES = [
    "skills/data_analysis/renderer.py",
    "skills/data_analysis/assessment_renderer.py",
    "skills/instruments/pendulum_lab/report.py",
    "skills/learning/components/linearisation.py",
    "skills/learning/components/linearisation_error_bars.py",
]

IMPORT = (
    "from skills.data_analysis.graph_localization "
    "import localize_figure"
)

total = 0

for filename in FILES:

    path = Path(filename)
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    offsets = [0]

    for line in source.splitlines(keepends=True):
        offsets.append(
            offsets[-1] + len(line.encode("utf-8"))
        )

    changes = []

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "plotly_chart"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "st"
        ):
            continue

        argument = node.args[0] if node.args else next(
            (
                kw.value for kw in node.keywords
                if kw.arg == "figure_or_data"
            ),
            None
        )

        if argument is None:
            print("Skipped:", filename, node.lineno)
            continue

        if (
            isinstance(argument, ast.Call)
            and isinstance(argument.func, ast.Name)
            and argument.func.id == "localize_figure"
        ):
            continue

        if isinstance(argument, ast.Starred):
            continue

        start = (
            offsets[argument.lineno - 1]
            + argument.col_offset
        )

        end = (
            offsets[argument.end_lineno - 1]
            + argument.end_col_offset
        )

        changes.append((start, end))

    if not changes:
        continue

    raw = source.encode("utf-8")

    for start, end in sorted(changes, reverse=True):

        raw = (
            raw[:start]
            + b"localize_figure("
            + raw[start:end]
            + b")"
            + raw[end:]
        )

    result = raw.decode("utf-8")

    if IMPORT not in result:

        parsed = ast.parse(result)
        position = 0

        for index, statement in enumerate(parsed.body):

            if (
                index == 0
                and isinstance(statement, ast.Expr)
                and isinstance(statement.value, ast.Constant)
                and isinstance(statement.value.value, str)
            ):
                position = statement.end_lineno
                continue

            if (
                isinstance(statement, ast.ImportFrom)
                and statement.module == "__future__"
            ):
                position = statement.end_lineno
                continue

            break

        lines = result.splitlines(keepends=True)
        lines.insert(position, IMPORT + "\n")
        result = "".join(lines)

    compile(result, filename, "exec")

    shutil.copy2(
        path,
        path.with_suffix(".py.backup_interactive_locale")
    )

    path.write_text(result, encoding="utf-8")

    total += len(changes)

    print(filename, ":", len(changes), "graphs")

print("Total localized:", total)
