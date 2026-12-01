import csv
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).parent

files = list(ROOT.glob("benchmark_*.csv"))

if not files:
    raise SystemExit("No benchmark results found.")

path = max(files, key=lambda p: p.stat().st_mtime)

with path.open(encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

valid = []
errors = []
unverified = 0
verified = 0
missing = 0

print("\nHYPOTHESIS ASSESSMENT REPORT")
print("=" * 65)
print("File:", path.name)

for row in rows:

    if row["error"]:
        errors.append(row)
        print(row["case_id"], "ERROR:", row["error"])
        continue

    result = json.loads(row["assessment_json"])
    valid.append(result)

    print(
        "\n",
        row["case_id"],
        row["type"],
        result["total_score"],
        "/",
        result["maximum_score"]
    )

    print(
        "Physics:",
        result["physical_consistency"]
    )

    for key, criterion in result["criteria"].items():

        status = criterion.get(
            "evidence_status", "unknown"
        )

        print(
            key,
            criterion["score"],
            "/2",
            "| Evidence:", status
        )

        if status == "verified":
            verified += 1
        elif status == "unverified":
            unverified += 1
        elif status == "not_provided":
            missing += 1

print("\n" + "=" * 65)
print("SUMMARY")
print("Total requests:", len(rows))
print("Successful:", len(valid))
print("Failed:", len(errors))
print("Verified evidence:", verified)
print("Unverified evidence:", unverified)
print("Missing evidence:", missing)

if valid:
    print(
        "Mean score:",
        round(
            mean(r["total_score"] for r in valid),
            2
        )
    )

if verified + unverified:
    print(
        "Evidence verification rate:",
        round(
            100 * verified / (verified + unverified),
            2
        ),
        "%"
    )

print("\nFinished.")
