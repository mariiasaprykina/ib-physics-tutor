import os
import json

import streamlit as st

from openai import OpenAI

from skills.inquiry.tutor.engine import MODEL

from .conceptual_prompt import (
    CONCEPTUAL_ASSESSMENT_PROMPT
)

from .conceptual_rubric import (
    CONCEPTUAL_RUBRIC,
    RUBRIC_VERSION
)

from .conceptual_schema import (
    build_conceptual_schema
)

from .conceptual_validator import (
    validate_conceptual_assessment
)

from .physical_context import (
    get_physical_context
)


PROMPT_VERSION = "1.0"


def get_api_key():

    key = os.getenv("OPENAI_API_KEY")

    if not key:

        try:
            key = st.secrets["OPENAI_API_KEY"]
        except (KeyError, FileNotFoundError):
            key = None

    if not key:
        raise RuntimeError("OpenAI API key is missing.")

    return key.strip()


def assess_conceptual_reasoning(
    scenario_id,
    original_dataset,
    transformed_dataset,
    answers
):

    student_answers = {
        "interpretation":
            answers.get("interpretation", ""),
        "conclusion":
            answers.get("conclusion", "")
    }

    if any(
        len(str(value)) > 4000
        for value in student_answers.values()
    ):
        raise ValueError("Student answer is too long.")

    client = OpenAI(
        api_key=get_api_key(),
        timeout=45,
        max_retries=1
    )

    payload = {

        "scenario_id": scenario_id,

        "physical_context":
            get_physical_context(scenario_id),

        "rubric": CONCEPTUAL_RUBRIC,

        "original_data":
            original_dataset.to_records(),

        "transformed_data":
            transformed_dataset.to_records(),

        "selected_transformations": {
            "x": answers.get("x_transformation"),
            "y": answers.get("y_transformation")
        },

        "student_lines": answers.get("lines"),

        "student_calculations": {
            "gradient": answers.get("gradient"),
            "intercept": answers.get("intercept"),
            "gradient_uncertainty":
                answers.get("gradient_uncertainty"),
            "units": answers.get("units")
        },

        "student_answers": student_answers
    }

    response = client.responses.create(

        model=MODEL,

        instructions=CONCEPTUAL_ASSESSMENT_PROMPT,

        input=json.dumps(
            payload,
            ensure_ascii=False
        ),

        temperature=0,

        max_output_tokens=3500,

        store=False,

        text={
            "format": {
                "type": "json_schema",
                "name": "graph_conceptual_assessment",
                "strict": True,
                "schema": build_conceptual_schema()
            }
        }
    )

    if response.status != "completed":
        raise RuntimeError(
            "AI assessment was not completed."
        )

    if not response.output_text:
        raise RuntimeError(
            "Empty AI assessment response."
        )

    results = validate_conceptual_assessment(
        response.output_text,
        student_answers
    )

    return {

        "model": MODEL,

        "response_id": response.id,

        "rubric_version": RUBRIC_VERSION,

        "prompt_version": PROMPT_VERSION,

        "results": results
    }
