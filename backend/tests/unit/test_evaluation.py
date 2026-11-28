from pathlib import Path

import pytest
from pydantic import ValidationError

from app.evaluation.schema import (
    EvaluationDataset,
    IncompleteEvaluationDatasetError,
    score_dataset,
)


@pytest.fixture
def candidate_dataset() -> EvaluationDataset:
    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "rules_eval_100.json"
    return EvaluationDataset.model_validate_json(fixture_path.read_text(encoding="utf-8"))


def test_pre_generated_candidate_dataset_validates_without_becoming_gold(candidate_dataset):
    assert candidate_dataset.count == 100
    assert all(record.verification_status == "pending" for record in candidate_dataset.records)
    assert all(record.expected_answer is None for record in candidate_dataset.records)
    assert all(not record.relevant_rules for record in candidate_dataset.records)


def test_candidate_dataset_cannot_be_scored_before_verification(candidate_dataset):
    with pytest.raises(IncompleteEvaluationDatasetError) as exc_info:
        score_dataset(candidate_dataset, {})

    assert len(exc_info.value.case_ids) == 100


def test_dataset_rejects_mismatched_count(candidate_dataset):
    raw = candidate_dataset.model_dump(mode="json")
    raw["count"] = 99

    with pytest.raises(ValidationError, match="Dataset count"):
        EvaluationDataset.model_validate(raw)


def test_verified_case_requires_source_and_verification_provenance(candidate_dataset):
    raw = candidate_dataset.model_dump(mode="json")
    record = raw["records"][0]
    record.update(
        {
            "verification_status": "verified",
            "expected_answer": "A verified outcome.",
            "evaluation_group": "foundational",
        }
    )

    with pytest.raises(ValidationError, match="relevant rule references"):
        EvaluationDataset.model_validate(raw)


def test_foundational_accuracy_requires_perfect_score(candidate_dataset):
    dataset = _scoring_dataset(candidate_dataset, foundational_count=20)
    outcomes = {case.id: True for case in dataset.records}
    outcomes[dataset.records[0].id] = False

    report = score_dataset(dataset, outcomes)

    foundational = next(score for score in report.scores if score.group == "foundational")
    assert foundational.accuracy == 0.95
    assert not foundational.passed


def test_complex_accuracy_accepts_exactly_95_percent(candidate_dataset):
    dataset = _scoring_dataset(candidate_dataset, foundational_count=80)
    outcomes = {case.id: True for case in dataset.records}
    outcomes[dataset.records[80].id] = False

    report = score_dataset(dataset, outcomes)

    complex_score = next(score for score in report.scores if score.group == "complex")
    assert complex_score.accuracy == 0.95
    assert complex_score.passed


def _scoring_dataset(
    candidate_dataset: EvaluationDataset, foundational_count: int
) -> EvaluationDataset:
    raw = candidate_dataset.model_dump(mode="json")
    for index, record in enumerate(raw["records"]):
        record.update(
            {
                "expected_answer": "Verified expected outcome.",
                "relevant_rules": ["CR 100.1"],
                "rules_version": "2026-11-28",
                "verification_status": "verified",
                "evaluation_group": ("foundational" if index < foundational_count else "complex"),
                "verification_provenance": "Manually verified for evaluator unit test.",
            }
        )
    return EvaluationDataset.model_validate(raw)
