import json
from pathlib import Path


ROOT = Path(__file__).parent

SKILL_FIELDS = {
    "I1.05": "independent",
    "I1.06": "dependent",
    "I1.07": "controlled"
}


def load_variable_tasks():

    tasks = json.loads(
        (ROOT / "variables.json")
        .read_text(encoding="utf-8")
    )

    for task in tasks:

        variables = set(task["variables"])

        independent = task["independent"]
        dependent = task["dependent"]
        controlled = set(task["controlled"])

        assert independent in variables
        assert dependent in variables
        assert independent != dependent
        assert controlled <= variables
        assert independent not in controlled
        assert dependent not in controlled

    return tasks


def evaluate_variables(skill_id, task, answer):

    if skill_id not in SKILL_FIELDS:
        raise ValueError("Unsupported skill")

    field = SKILL_FIELDS[skill_id]

    expected = task[field]

    if field == "controlled":

        if not isinstance(answer, (list, tuple, set)):
            raise ValueError("Expected multiple selections")

        selected = set(answer)
        required = set(expected)

        if not selected <= set(task["variables"]):
            raise ValueError("Unknown variable")

        correct = selected == required

        return {
            "is_correct": correct,
            "correct_selections": sorted(
                selected & required
            ),
            "missing": sorted(
                required - selected
            ),
            "incorrect": sorted(
                selected - required
            ),
            "expected": sorted(required)
        }

    if answer not in task["variables"]:
        raise ValueError("Unknown variable")

    return {
        "is_correct": answer == expected,
        "expected": expected,
        "selected": answer
    }
