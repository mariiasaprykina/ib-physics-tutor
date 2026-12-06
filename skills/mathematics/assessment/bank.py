import json

from pathlib import Path

from skills.data_analysis.dataset import (
    ExperimentalDataset,
    Variable,
)


ROOT = Path(__file__).parent


def get_assessment_tasks(level="SL"):

    path = ROOT / "content" / "linearisation.json"

    tasks = json.loads(
        path.read_text(encoding="utf-8")
    )

    if level == "SL":

        return [
            task for task in tasks
            if task["level"] == "SL"
        ]

    if level == "HL":

        return tasks

    raise ValueError("Unsupported physics level")


def build_assessment_dataset(task):

    dataset = ExperimentalDataset(
        title=task["title"],
        x_variable=Variable(**task["x"]),
        y_variable=Variable(**task["y"]),
        measurements=[],
    )

    for x, y in task["measurements"]:

        dataset.add_measurement(x, y)

    return dataset
