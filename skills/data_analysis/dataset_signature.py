import hashlib
import json


def dataset_signature(dataset):

    payload = {
        "x_variable": {
            "name": dataset.x_variable.name,
            "symbol": dataset.x_variable.symbol,
            "unit": dataset.x_variable.unit
        },
        "y_variable": {
            "name": dataset.y_variable.name,
            "symbol": dataset.y_variable.symbol,
            "unit": dataset.y_variable.unit
        },
        "measurements": dataset.to_records()
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def is_analysis_current(dataset, analysis):

    if not analysis:
        return False

    return (
        analysis.get("dataset_signature")
        == dataset_signature(dataset)
    )
