import os
import json
from pathlib import Path
from openai import OpenAI
from skills.curriculum import SKILLS_CURRICULUM

LANGUAGES = {
    "en": "English",
    "sk": "Slovak",
    "uk": "Ukrainian",
    "ru": "Russian",
    "cs": "Czech",
    "de": "German",
    "es": "Spanish",
    "fr": "French",
    "pl": "Polish",
    "hu": "Hungarian",
    "it": "Italian",
    "zh": "Simplified Chinese",
    "ja": "Japanese",
    "pt": "Portuguese",
    "ar": "Arabic",
}

OUTPUT = Path(__file__).parent / "locales"
OUTPUT.mkdir(exist_ok=True)

texts = [
    "Physics Skills",
    "Physics Skills Map",
    "Explore the practical, mathematical and scientific skills used in IB Physics.",
    "Categories",
    "Modules",
    "Skills",
    "modules",
    "skills",
    "TOOLS",
    "INQUIRY PROCESS",
    "Learning materials · Coming soon",
    "ScienceHub learning framework.",
    "Based on the IB Physics Tools and Inquiry categories.",
    "Individual modules and skills are a proposed ScienceHub curriculum, not an official IB checklist.",
    "Learning materials are under development.",
]

for group in SKILLS_CURRICULUM:
    texts.append(group["label"])
    texts.append(group["title"])

    for module, skills in group["modules"].items():
        texts.append(module)
        texts.extend(skills)

texts = list(dict.fromkeys(texts))

source = {text: text for text in texts}

(OUTPUT / "en.json").write_text(
    json.dumps(source, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

for code, language in LANGUAGES.items():

    if code == "en":
        continue

    path = OUTPUT / f"{code}.json"

    if path.exists():
        existing = json.loads(
            path.read_text(encoding="utf-8")
        )

        if set(existing) == set(source) and all(
            isinstance(v, str) and v.strip()
            for v in existing.values()
        ):
            print(f"Skipped {language}: already complete")
            continue

    print(f"Translating {language}...", flush=True)

    prompt = f"""
Translate the values of the supplied JSON dictionary
from English into {language}.

Context: IB Diploma Programme Physics education,
experimental techniques, measurement, mathematics,
scientific inquiry and data analysis.

Requirements:
- Preserve every English JSON key exactly.
- Translate only the values.
- Use standard scientific terminology.
- Use terminology appropriate for secondary school physics.
- Distinguish accuracy, precision, resolution,
  uncertainty, error, reliability and validity.
- Preserve the names IB Physics and ScienceHub.
- Do not add explanations or new entries.
- Return a JSON object only.

For Slovak use established Slovak physics terminology,
including neistota merania, rozlišovacia schopnosť,
moment sily and hmotnosť where appropriate.

JSON:
{json.dumps(source, ensure_ascii=False)}
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional translator "
                    "specialising in physics education."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    translated = json.loads(
        response.choices[0].message.content
    )

    if set(translated) != set(source):
        raise ValueError(f"Incorrect keys: {language}")

    if not all(
        isinstance(v, str) and v.strip()
        for v in translated.values()
    ):
        raise ValueError(f"Empty translations: {language}")

    path.write_text(
        json.dumps(
            translated,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print(f"Saved {language}: {len(translated)} entries")

print("All translations generated.")
