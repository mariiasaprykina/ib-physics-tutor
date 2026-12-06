import json

from .rubric import PLANNING_RUBRIC
from .planning_result import (
    SectionFeedback,
    PlanningAssessment
)


def validate_assessment(raw_response, student_plan):

    if isinstance(raw_response, str):

        raw_response = json.loads(raw_response)

    if not isinstance(raw_response, dict):

        raise ValueError("Invalid assessment format")

    sections = raw_response.get("sections")

    if not isinstance(sections, list):

        raise ValueError("Missing assessment sections")

    expected = set(PLANNING_RUBRIC)
    received = set()
    validated = []

    for section in sections:

        section_id = section.get("section_id")

        if section_id not in expected:

            raise ValueError(
                f"Unknown section: {section_id}"
            )

        if section_id in received:

            raise ValueError(
                f"Duplicate section: {section_id}"
            )

        received.add(section_id)

        score = section.get("score")

        if not student_plan.get(
            section_id, ""
        ).strip():

            score = 0

        for field in [
            "strengths",
            "improvement",
            "guiding_question"
        ]:

            if not isinstance(
                section.get(field), str
            ):

                raise ValueError(
                    f"Invalid feedback field: {field}"
                )

        validated.append(
            SectionFeedback(
                section_id=section_id,
                score=score,
                strengths=section["strengths"],
                improvement=section["improvement"],
                guiding_question=section["guiding_question"]
            )
        )

    if received != expected:

        raise ValueError(
            "Incomplete assessment"
        )

    return PlanningAssessment(
        sections=validated
    )
