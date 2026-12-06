import json
import os

import streamlit as st
from openai import OpenAI

from skills.inquiry.tutor.engine import MODEL
from .assessment_language import (
    get_assessment_language_instruction
)

from .rubric import PLANNING_RUBRIC
from .tutor_prompt import PLANNING_TUTOR_PROMPT
from .planning_validator import validate_assessment


PROMPT_VERSION = "1.1"


PHYSICAL_MODEL = {
    "investigation": "Simple pendulum: length and period",
    "relationship": "T = 2*pi*sqrt(L/g)",
    "linear_relationship": "T^2 = (4*pi^2/g)*L",
    "assumptions": [
        "Small initial angular displacement",
        "Negligible air resistance",
        "Light inextensible string",
        "Constant gravitational acceleration"
    ],
    "independent_variable": "Pendulum length",
    "dependent_variable": "Period of oscillation",
    "controlled_variables": [
        "Initial angular displacement",
        "Gravitational acceleration",
        "Bob mass"
    ],
    "measurement_method": (
        "Measure the duration of several complete "
        "oscillations and divide by their number."
    )
}


def build_schema():

    section_schema = {
        "type": "object",
        "properties": {
            "section_id": {
                "type": "string",
                "enum": list(PLANNING_RUBRIC)
            },
            "score": {
                "type": "integer",
                "enum": [0, 1, 2, 3]
            },
            "strengths": {
                "type": "string"
            },
            "improvement": {
                "type": "string"
            },
            "guiding_question": {
                "type": "string"
            }
        },
        "required": [
            "section_id",
            "score",
            "strengths",
            "improvement",
            "guiding_question"
        ],
        "additionalProperties": False
    }

    return {
        "type": "object",
        "properties": {
            "sections": {
                "type": "array",
                "items": section_schema
            }
        },
        "required": ["sections"],
        "additionalProperties": False
    }


def assess_investigation_plan(student_plan):

    if not any(
        str(value).strip()
        for value in student_plan.values()
    ):
        raise ValueError(
            "Enter at least one planning answer."
        )

    if any(
        len(str(value)) > 4000
        for value in student_plan.values()
    ):
        raise ValueError(
            "Each answer must contain fewer "
            "than 4001 characters."
        )

    api_key = (
        os.getenv("OPENAI_API_KEY")
        or st.secrets.get("OPENAI_API_KEY")
    )

    if not api_key:
        raise RuntimeError("API key missing")

    client = OpenAI(
        api_key=api_key.strip(),
        timeout=45,
        max_retries=1
    )

    instructions = (
        PLANNING_TUTOR_PROMPT
        + "\n\n"
        + get_assessment_language_instruction()
        + "\n\n"
        + """
Use the supplied physical model and rubric.

Assess all seven sections exactly once.

Accept scientifically valid alternative methods.

Do not disclose the supplied model formula
or provide a complete corrected investigation plan.

Return only the structured assessment.
"""
    )

    payload = {
        "physical_model": PHYSICAL_MODEL,
        "rubric": PLANNING_RUBRIC,
        "student_plan": student_plan
    }

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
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
                "name": "pendulum_planning_assessment",
                "strict": True,
                "schema": build_schema()
            }
        }
    )

    if response.status != "completed":
        raise RuntimeError(
            "Assessment response incomplete."
        )

    if not response.output_text:
        raise RuntimeError(
            "No assessment was returned."
        )

    return validate_assessment(
        response.output_text,
        student_plan
    )
