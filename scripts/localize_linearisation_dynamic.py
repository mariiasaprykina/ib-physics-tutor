import json
import shutil
from pathlib import Path

ROOT = Path("skills/mathematics")

PATCHES = {
    "practice_renderer.py": {

        'f"Completed stages: {stage}/{len(STAGES)}"':
            'skill_text("Completed stages: {current}/{total}", '
            'current=stage, total=len(STAGES))',

        'f"### Stage {stage + 1}: {STAGES[stage]}"':
            '"### " + skill_text("Stage {number}: {title}", '
            'number=stage + 1, title=skill_text(STAGES[stage]))',

        'f"Horizontal transformation: {pair[0]}"':
            'skill_text("Horizontal transformation: {value}", '
            'value=skill_text(pair[0]))',

        'f"Vertical transformation: {pair[1]}"':
            'skill_text("Vertical transformation: {value}", '
            'value=skill_text(pair[1]))',

        'f"Calculate **{name}** using the gradient."':
            'skill_text("Calculate **{quantity}** using the gradient.", '
            'quantity=skill_text(name))',

        'f"Your answer ({unit})"':
            'skill_text("Your answer ({unit})", unit=unit)',
    },

    "assessment/renderer.py": {

        'f"Question {stage + 1} of {len(STAGES)}"':
            'skill_text("Question {current} of {total}", '
            'current=stage + 1, total=len(STAGES))',

        'f"Horizontal axis: {pair[0]}"':
            'skill_text("Horizontal axis: {value}", '
            'value=skill_text(pair[0]))',

        'f"Vertical axis: {pair[1]}"':
            'skill_text("Vertical axis: {value}", '
            'value=skill_text(pair[1]))',

        'f"Radius: {task[\'radius\']} m"':
            'skill_text("Radius: {value} m", value=task["radius"])',

        'f"Wire length: {task[\'length\']} m"':
            'skill_text("Wire length: {value} m", value=task["length"])',

        'f"Calculate {task[\'parameter\']} "\n'
        '            f"({task[\'parameter_unit\']})"':
            'skill_text("Calculate {quantity} ({unit})", '
            'quantity=skill_text(task["parameter"]), '
            'unit=task["parameter_unit"])',

        '        label,\n':
            '        skill_text(label),\n',
    },

    "assessment/result_renderer.py": {

        'f"**{title}**"':
            '"**" + skill_text(title) + "**"',

        'f"{score:g}/{possible:g} marks"':
            'skill_text("{score}/{maximum} marks", '
            'score=f"{score:g}", maximum=f"{possible:g}")',
    },
}

for filename, replacements in PATCHES.items():

    path = ROOT / filename
    source = path.read_text(encoding="utf-8")
    original = source

    for old, new in replacements.items():

        if old in source:
            source = source.replace(old, new)
            print(filename, "UPDATED:", old)

        else:
            print(filename, "SKIPPED:", old)

    if source != original:

        compile(source, str(path), "exec")

        backup = path.with_suffix(
            ".py.backup_dynamic_locale"
        )

        if not backup.exists():
            shutil.copy2(path, backup)

        path.write_text(source, encoding="utf-8")

print("Dynamic localization patch completed")
