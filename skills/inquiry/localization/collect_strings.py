import ast
import json
from pathlib import Path

ROOT = Path("skills/inquiry")
OUTPUT = ROOT / "localization" / "locales"

strings = set()

for path in ROOT.rglob("*.py"):

    tree = ast.parse(
        path.read_text(encoding="utf-8")
    )

    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Name):
            continue

        if node.func.id != "skill_text":
            continue

        if not node.args:
            continue

        argument = node.args[0]

        if (
            isinstance(argument, ast.Constant)
            and isinstance(argument.value, str)
        ):
            strings.add(argument.value)

from skills.inquiry.tutor.actions import HELP_ACTIONS

for action in HELP_ACTIONS.values():
    strings.add(action["label"])

OUTPUT.mkdir(parents=True, exist_ok=True)

catalog = {
    text: text
    for text in sorted(strings)
}

path = OUTPUT / "en.json"

path.write_text(
    json.dumps(
        catalog,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("Collected interface strings:", len(catalog))
print("Saved:", path)
