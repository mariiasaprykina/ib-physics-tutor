import argparse
import json
import shutil
from pathlib import Path
from datetime import datetime

from openai import OpenAI

from skills.inquiry.localization.translator import (
    translate_batch,
    get_api_key,
    LANGUAGES,
)

from skills.inquiry.localization.validation import (
    validate_batch,
)

LOCALES = Path("skills/locales")


def load_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


def save_json(path, data):
    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    temporary.replace(path)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--languages",
        nargs="+",
        default=["sk", "uk", "ru"]
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=10
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None
    )

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    args = parser.parse_args()

    if not 1 <= args.batch_size <= 25:
        parser.error("Batch size must be 1–25")

    if args.limit is not None and args.limit < 1:
        parser.error("Limit must be positive")

    source = load_json(LOCALES / "en.json")

    client = None

    if args.apply:
        client = OpenAI(
            api_key=get_api_key(),
            timeout=90,
            max_retries=1
        )

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup = LOCALES / "backups" / stamp

    for code in args.languages:

        if code == "en" or code not in LANGUAGES:
            print(code, "Skipped")
            continue

        path = LOCALES / f"{code}.json"

        existing = load_json(path) if path.exists() else {}

        missing = [
            text for text in source
            if not isinstance(existing.get(text), str)
            or not existing[text].strip()
        ]

        print(
            f"\n{LANGUAGES[code]}:"
            f" {len(missing)} missing translations"
        )

        if args.limit:
            missing = missing[:args.limit]

        print("Selected:", len(missing))
        print("Characters:", sum(map(len, missing)))

        if not args.apply or not missing:
            continue

        backup.mkdir(
            parents=True,
            exist_ok=True
        )

        if path.exists():
            shutil.copy2(path, backup / path.name)

        completed = 0

        for start in range(
            0, len(missing), args.batch_size
        ):

            batch = missing[
                start:start + args.batch_size
            ]

            translated = translate_batch(
                client,
                batch,
                LANGUAGES[code]
            )

            errors = validate_batch(translated)

            if errors:
                raise ValueError(errors)

            existing.update(translated)

            save_json(path, existing)

            completed += len(batch)

            print(
                code,
                f"{completed}/{len(missing)} saved",
                flush=True
            )

    print(
        "\nFinished.",
        "APPLIED" if args.apply else "PREVIEW"
    )


if __name__ == "__main__":
    main()
