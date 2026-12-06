import json
from pathlib import Path

from skills.data_analysis.dataset import (
    ExperimentalDataset,
    Variable,
)

BANK_PATH = (
    Path(__file__).parent
    / "content"
    / "linearisation_practice.json"
)


def get_practice_tasks(level="SL"):

    tasks = json.loads(
        BANK_PATH.read_text(encoding="utf-8")
    )

    if level == "SL":

        return [
            task for task in tasks
            if task["level"] == "SL"
        ]

    if level == "HL":

        return tasks

    raise ValueError("Unsupported physics level")


def build_practice_dataset(task):

    dataset = ExperimentalDataset(
        title=task["title"],
        x_variable=Variable(**task["x"]),
        y_variable=Variable(**task["y"]),
        measurements=[]
    )

    for x, y in task["measurements"]:

        dataset.add_measurement(
            x=x,
            y=y
        )

    return dataset
