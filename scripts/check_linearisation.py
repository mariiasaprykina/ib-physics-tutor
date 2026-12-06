from skills.mathematics.practice_renderer import STAGES
from skills.mathematics.prerequisites import get_prerequisites
from skills.mathematics.difficulties import get_possible_difficulties
from skills.mathematics.practice_bank import get_practice_tasks
from skills.mathematics.gradient_units import get_gradient_unit
from skills.mathematics.intercept import get_intercept_question

errors = []

print("\n=== PRACTICE STAGES ===")

for stage, title in enumerate(STAGES):

    print(f"\nStage {stage}: {title}")

    for name, check in [
        ("Prerequisites", lambda: get_prerequisites("T3.27", stage)),
        ("Difficulties", lambda: get_possible_difficulties(stage)),
    ]:
        try:
            result = check()
            if result:
                print(f"  {name}: OK")
            else:
                errors.append(f"Stage {stage}: missing {name}")
                print(f"  {name}: MISSING")
        except Exception as error:
            errors.append(f"Stage {stage}: {name}: {error}")

print("\n=== TASK BANK ===")

for level in ["SL", "HL"]:

    for task in get_practice_tasks(level):

        try:
            for pair in task["accepted_pairs"]:
                get_gradient_unit(task["id"], pair)

            question = get_intercept_question(task["id"])

            assert 0 <= question["correct"] < len(question["options"])

            print(level, task["id"], "OK")

        except Exception as error:
            errors.append(f"{task['id']}: {error}")

if len(STAGES) != 7:
    errors.append("Expected seven practice stages")

print("\n=== VALIDATION SUMMARY ===")

if errors:
    for error in errors:
        print("ERROR:", error)
    raise SystemExit(1)
else:
    print("All structural checks passed")
