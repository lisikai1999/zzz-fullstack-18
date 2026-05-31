import pytest
from app.services.algorithm.annealing import simulated_annealing
from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution


def test_total_score_constraint(db, sample_questions, generation_params):
    solution, penalty = simulated_annealing(sample_questions, generation_params)
    total_score = sum(q.score for q in solution)
    assert abs(total_score - 100) < 1.0, f"Total score {total_score} deviates too much from 100"


def test_type_count_constraint(db, sample_questions, generation_params):
    solution, penalty = simulated_annealing(sample_questions, generation_params)
    type_counts = {}
    for q in solution:
        type_counts[q.question_type] = type_counts.get(q.question_type, 0) + 1

    for qtype, spec in generation_params.type_distribution.items():
        actual = type_counts.get(qtype, 0)
        assert actual == spec.count, f"Expected {spec.count} {qtype}, got {actual}"


def test_difficulty_distribution_constraint(db, sample_questions, generation_params):
    solution, penalty = simulated_annealing(sample_questions, generation_params)
    total = len(solution)
    easy = sum(1 for q in solution if q.difficulty <= 2) / total
    medium = sum(1 for q in solution if q.difficulty == 3) / total
    hard = sum(1 for q in solution if q.difficulty >= 4) / total

    tolerance = generation_params.difficulty_tolerance + 0.05
    assert abs(easy - generation_params.difficulty_distribution.easy) <= tolerance, \
        f"Easy ratio {easy:.2f} outside tolerance of {generation_params.difficulty_distribution.easy}"
    assert abs(medium - generation_params.difficulty_distribution.medium) <= tolerance, \
        f"Medium ratio {medium:.2f} outside tolerance of {generation_params.difficulty_distribution.medium}"
    assert abs(hard - generation_params.difficulty_distribution.hard) <= tolerance, \
        f"Hard ratio {hard:.2f} outside tolerance of {generation_params.difficulty_distribution.hard}"


def test_total_score_exact_with_matching_config(db, sample_questions):
    params = GenerationParams(
        title="Exact Score Test",
        type_distribution={
            "single_choice": TypeSpec(count=20, score_each=2.0),
            "multiple_choice": TypeSpec(count=5, score_each=4.0),
            "true_false": TypeSpec(count=10, score_each=1.0),
            "fill_blank": TypeSpec(count=5, score_each=2.0),
            "short_answer": TypeSpec(count=2, score_each=10.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
    )
    solution, penalty = simulated_annealing(sample_questions, params)
    total_score = sum(q.score for q in solution)
    assert total_score == 100.0, f"Expected exactly 100, got {total_score}"
