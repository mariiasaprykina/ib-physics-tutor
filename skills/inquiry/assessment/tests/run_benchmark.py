import os
import csv
import json
import argparse

from pathlib import Path
from datetime import datetime, timezone

import streamlit as st

from skills.inquiry.assessment.evaluator import (
    evaluate_hypothesis,
    CRITERIA
)


ROOT = Path(__file__).parent


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=3
    )

    parser.add_argument(
        "--repeats",
        type=int,
        default=1
    )

    args = parser.parse_args()

    if not 1 <= args.limit <= 10:
        raise ValueError("Limit must be between 1 and 10")

    if not 1 <= args.repeats <= 5:
        raise ValueError("Repeats must be between 1 and 5")

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        api_key = st.secrets.get("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError("API key not found")

    cases = json.loads(
        (ROOT / "hypothesis_cases.json")
        .read_text(encoding="utf-8")
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    output = ROOT / f"benchmark_{timestamp}.csv"

    fields = [
        "case_id",
        "type",
        "repeat",
        "hypothesis",
        "total_score",
        *CRITERIA,
        "physical_consistency",
        "model",
        "rubric_version",
        "prompt_version",
        "physical_model_version",
        "response_id",
        "assessment_json",
        "error"
    ]

    with output.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()

        for case in cases[:args.limit]:

            for repeat in range(1, args.repeats + 1):

                row = {
                    "case_id": case["id"],
                    "type": case["type"],
                    "repeat": repeat,
                    "hypothesis": case["hypothesis"]
                }

                try:

                    result = evaluate_hypothesis(
                        hypothesis=case["hypothesis"],
                        experiment_id="LEN-RULER-01",
                        api_key=api_key.strip(),
                        language="English"
                    )

                    row.update({
                        "total_score": result["total_score"],
                        "physical_consistency":
                            result["physical_consistency"],
                        "model": result["model"],
                        "rubric_version":
                            result["rubric_version"],
                        "prompt_version":
                            result["prompt_version"],
                        "physical_model_version":
                            result["physical_model_version"],
                        "response_id":
                            result["response_id"],
                        "assessment_json": json.dumps(
                            result,
                            ensure_ascii=False
                        )
                    })

                    for key in CRITERIA:

                        row[key] = (
                            result["criteria"][key]["score"]
                        )

                    print(
                        case["id"],
                        "Repeat:", repeat,
                        "Score:", result["total_score"],
                        "Physics:",
                        result["physical_consistency"]
                    )

                except Exception as exc:

                    row["error"] = type(exc).__name__

                    print(
                        case["id"],
                        "ERROR:",
                        type(exc).__name__
                    )

                writer.writerow(row)
                file.flush()

    print("Results saved:", output)


if __name__ == "__main__":
    main()
