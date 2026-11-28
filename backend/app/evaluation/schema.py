from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

EvaluationGroup = Literal["foundational", "complex"]
Difficulty = Literal[
    "beginner",
    "intermediate",
    "advanced",
    "expert",
    "master",
    "judge_challenge",
]

ACCURACY_TARGETS: dict[EvaluationGroup, float] = {
    "foundational": 1.0,
    "complex": 0.95,
}


class EvaluationCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[A-Z]+-\d{3}$")
    question: str = Field(min_length=1)
    difficulty: Difficulty
    category: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    cards_or_mechanics: list[str] = Field(min_length=1)
    expected_answer: str | None = None
    relevant_rules: list[str] = Field(default_factory=list)
    source_url: HttpUrl | None = None
    provenance: str = Field(min_length=1)
    verification_status: Literal["pending", "verified"]
    rules_version: str | None = None
    evaluation_group: EvaluationGroup | None = None
    verification_provenance: str | None = None

    @model_validator(mode="after")
    def verified_case_has_ground_truth(self) -> EvaluationCase:
        if self.verification_status == "verified":
            if not self.expected_answer or not self.expected_answer.strip():
                raise ValueError("Verified cases require an expected answer")
            if not self.relevant_rules:
                raise ValueError("Verified cases require relevant rule references")
            if not self.rules_version:
                raise ValueError("Verified cases require a rules version")
            if not self.evaluation_group:
                raise ValueError("Verified cases require an evaluation group")
            if not self.verification_provenance:
                raise ValueError("Verified cases require verification provenance")
        return self


class EvaluationDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset_name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    description: str = Field(min_length=1)
    count: int = Field(ge=1)
    records: list[EvaluationCase] = Field(min_length=1)

    @model_validator(mode="after")
    def count_and_ids_match_records(self) -> EvaluationDataset:
        if self.count != len(self.records):
            raise ValueError("Dataset count must match the number of records")
        ids = [record.id for record in self.records]
        if len(ids) != len(set(ids)):
            raise ValueError("Dataset record IDs must be unique")
        return self


class GroupScore(BaseModel):
    group: EvaluationGroup
    total_cases: int
    correct_cases: int
    accuracy: float
    required_accuracy: float
    passed: bool


class EvaluationReport(BaseModel):
    dataset_name: str
    dataset_version: str
    total_cases: int
    scores: list[GroupScore]


class IncompleteEvaluationDatasetError(ValueError):
    """Raised when scoring is attempted before all cases have verified labels."""

    def __init__(self, case_ids: list[str]) -> None:
        self.case_ids = case_ids
        super().__init__(
            "Evaluation requires verified cases with assigned groups: " + ", ".join(case_ids)
        )


def score_dataset(
    dataset: EvaluationDataset,
    outcomes: Mapping[str, bool],
) -> EvaluationReport:
    incomplete_ids = [
        case.id
        for case in dataset.records
        if case.verification_status != "verified" or case.evaluation_group is None
    ]
    if incomplete_ids:
        raise IncompleteEvaluationDatasetError(incomplete_ids)

    known_ids = {case.id for case in dataset.records}
    unknown_ids = set(outcomes) - known_ids
    if unknown_ids:
        raise ValueError("Unknown evaluation result IDs: " + ", ".join(sorted(unknown_ids)))

    scores = []
    for group, target in ACCURACY_TARGETS.items():
        cases = [case for case in dataset.records if case.evaluation_group == group]
        if not cases:
            raise ValueError(f"Evaluation dataset has no cases in the {group} group")
        correct = sum(outcomes.get(case.id, False) for case in cases)
        accuracy = correct / len(cases)
        scores.append(
            GroupScore(
                group=group,
                total_cases=len(cases),
                correct_cases=correct,
                accuracy=accuracy,
                required_accuracy=target,
                passed=accuracy >= target,
            )
        )

    return EvaluationReport(
        dataset_name=dataset.dataset_name,
        dataset_version=dataset.version,
        total_cases=len(dataset.records),
        scores=scores,
    )
