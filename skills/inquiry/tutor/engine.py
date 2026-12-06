import json
import os

import streamlit as st

from openai import OpenAI

from translations import get_language_instruction
from skills.inquiry.localization.student_context import build_terminology_query
from skills.inquiry.localization.ai_context import get_ai_terminology_context

from skills.inquiry.tutor.prompts import (
    get_tutor_prompt
)


MODEL = "gpt-4.1-mini"


def get_tutor_response(
    skill_id,
    context,
    messages,
    draft=""
):

    api_key = (
        os.getenv("OPENAI_API_KEY")
        or st.secrets.get("OPENAI_API_KEY")
    )

    if not api_key:
        raise RuntimeError("API key missing")

    client = OpenAI(
        api_key=api_key.strip(),
        timeout=30,
        max_retries=1
    )


    if skill_id == "T3.27":

        from skills.mathematics.tutor_prompts import (
            MATHEMATICS_TUTOR_PROMPT
        )

        teaching_prompt = MATHEMATICS_TUTOR_PROMPT

    elif context.get("mode") == "learn":

        from skills.inquiry.tutor.learning_prompt import (
            LEARNING_PROMPT
        )

        teaching_prompt = LEARNING_PROMPT

    else:

        teaching_prompt = get_tutor_prompt(skill_id)

    terminology_query = build_terminology_query(
        context, messages, draft
    )

    instructions = (
        teaching_prompt
        + "\\n"
        + str(get_language_instruction())
        + "\n\n"
        + get_ai_terminology_context(**terminology_query)
    )


    adaptive_instruction = context.get(
        "_adaptive_instruction"
    )

    if adaptive_instruction:
        instructions += (
            "\n\n" + adaptive_instruction
        )

    payload = {
        "experiment_context": context,
        "student_draft": draft[:4000],
        "conversation": messages[-12:]
    }

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=json.dumps(
            payload,
            ensure_ascii=False
        ),
        max_output_tokens=600,
        temperature=0.3,
        store=False
    )

    if response.status != "completed":
        raise RuntimeError("Incomplete tutor response")

    answer = response.output_text.strip()

    if not answer:
        raise RuntimeError("Empty tutor response")

    return answer
