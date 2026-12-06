from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class SectionFeedback:

    section_id: str
    score: int
    strengths: str
    improvement: str
    guiding_question: str

    def __post_init__(self):

        if type(self.score) is not int:
            raise ValueError("Score must be an integer")

        if not 0 <= self.score <= 3:
            raise ValueError("Score must be between 0 and 3")

    def to_dict(self):
        return asdict(self)


@dataclass
class PlanningAssessment:

    sections: list[SectionFeedback]

    @property
    def total_score(self):

        return sum(
            section.score
            for section in self.sections
        )

    @property
    def maximum_score(self):

        return len(self.sections) * 3

    @property
    def percentage(self):

        if self.maximum_score == 0:
            return 0.0

        return (
            self.total_score
            / self.maximum_score
            * 100
        )

    def to_dict(self):

        return {
            "total_score": self.total_score,
            "maximum_score": self.maximum_score,
            "percentage": self.percentage,
            "sections": [
                section.to_dict()
                for section in self.sections
            ]
        }
