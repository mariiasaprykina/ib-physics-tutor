import argparse
import json
import re
import shutil

from pathlib import Path
from datetime import datetime

from skills.inquiry.localization.si_notation import SI_UNITS


ROOT = Path("skills/locales")
PATTERN = re.compile(r"\(([^()]*)\)")


def fix_translation(original, translation):

    original_units = set(
        PATTERN.findall(original)
    )

    def replace(match):

        unit = match.group(1)

        expected = SI_UNITS.get(unit)

        if expected and expected in original_units:
            return f"({expected})"

        return match.group(0)

    return PATTERN.sub(replace, translation)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    args = parser.parse_args()

    english = json.loads(
        (ROOT / "en.json").read_text(
            encoding="utf-8"
        )
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    total = 0

    for language in ("sk", "uk", "ru"):

        path = ROOT / f"{language}.json"

        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        changes = 0

        for key, original in english.items():

            translation = data.get(key)

            if not isinstance(translation, str):
                continue

            corrected = fix_translation(
                original,
                translation
            )

            if corrected != translation:

                changes += 1
                data[key] = corrected

                print(f"\n[{language.upper()}]")
                print("BEFORE:", translation)
                print("AFTER:", corrected)

        if args.apply and changes:

            backup = path.with_suffix(
                f".json.backup_si_{timestamp}"
            )

            shutil.copy2(path, backup)

            temporary = path.with_suffix(".json.tmp")

            temporary.write_text(
                json.dumps(
                    data,
                    ensure_ascii=False,
                    indent=2
                ) + "\n",
                encoding="utf-8"
            )

            temporary.replace(path)

        total += changes

        print(
            language.upper(),
            "Changed entries:",
            changes
        )

    print("\nTotal entries:", total)

    print(
        "Changes saved"
        if args.apply
        else "Preview only"
    )


if __name__ == "__main__":
    main()
