import json
import os
import shutil
from pathlib import Path
from datetime import datetime

from openai import OpenAI

MODEL = "gpt-4.1-mini"

SOURCE = Path(
    "skills/inquiry/localization/locales/en.json"
)

LOCALES = Path("skills/locales")

LANGUAGES = {
    "en": "English",
    "sk": "Slovak",
    "uk": "Ukrainian",
    "ru": "Russian",
    "cs": "Czech",
    "de": "German",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
    "pl": "Polish",
    "hu": "Hungarian",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "ar": "Arabic",
    "hi": "Hindi",
    "pt": "Portuguese",
    "tr": "Turkish",
    "vi": "Vietnamese",
    "ro": "Romanian",
    "nl": "Dutch",
    "id": "Indonesian",
    "th": "Thai"
}


def load_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


def get_api_key():

    key = os.getenv("OPENAI_API_KEY")

    if not key:
        import streamlit as st
        key = st.secrets.get("OPENAI_API_KEY")

    if not key:
        raise RuntimeError("API key missing")

    return key.strip()


def translate_batch(client, texts, language):

    instructions = f"""
You are a professional educational translator
specializing in physics and IB education.

Translate the supplied interface strings
into {language}.

Requirements:
- Use accurate scientific terminology.
- Use natural language suitable for students.
- Preserve the meaning of every string.
- Keep IB and AI abbreviations.
- Do not add explanations.
- Do not change JSON keys.
- Return a JSON object with exactly the supplied keys.
- Every value must be a non-empty translated string.
"""

    schema = {
        "type": "object",
        "properties": {
            text: {"type": "string"}
            for text in texts
        },
        "required": texts,
        "additionalProperties": False
    }

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=json.dumps(
            {text: text for text in texts},
            ensure_ascii=False
        ),
        text={
            "format": {
                "type": "json_schema",
                "name": "translations",
                "strict": True,
                "schema": schema
            }
        },
        temperature=0,
        max_output_tokens=6000,
        store=False
    )

    if response.status != "completed":
        raise RuntimeError("Incomplete translation")

    result = json.loads(response.output_text)

    if set(result) != set(texts):
        raise ValueError("Translation keys mismatch")

    if any(
        not isinstance(value, str)
        or not value.strip()
        for value in result.values()
    ):
        raise ValueError("Empty translation")

    return result


def main():

    source = load_json(SOURCE)

    client = OpenAI(
        api_key=get_api_key(),
        timeout=60,
        max_retries=1
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_dir = (
        LOCALES / "backups" / timestamp
    )

    backup_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    for path in sorted(LOCALES.glob("*.json")):

        code = path.stem
        language = LANGUAGES.get(code)

        if not language:
            print(code, "Skipped: unknown language")
            continue

        existing = load_json(path)

        missing = [
            text for text in source
            if text not in existing
            or not str(existing[text]).strip()
        ]

        if not missing:
            print(code, "Already complete")
            continue

        print(
            code,
            f"Translating {len(missing)} strings..."
        )

        try:

            translated = {}

            if code == "en":

                translated = {
                    text: text for text in missing
                }

            else:

                for start in range(
                    0, len(missing), 25
                ):

                    batch = missing[start:start + 25]

                    translated.update(
                        translate_batch(
                            client,
                            batch,
                            language
                        )
                    )

            shutil.copy2(
                path,
                backup_dir / path.name
            )

            existing.update(translated)

            temporary = path.with_suffix(".tmp")

            temporary.write_text(
                json.dumps(
                    existing,
                    ensure_ascii=False,
                    indent=2
                ),
                encoding="utf-8"
            )

            temporary.replace(path)

            print(
                code,
                f"OK: {len(translated)} new translations"
            )

        except Exception as exc:

            print(
                code,
                "ERROR:",
                type(exc).__name__,
                str(exc)
            )

    print("Translation process finished")


if __name__ == "__main__":
    main()
