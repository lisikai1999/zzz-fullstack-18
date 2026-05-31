import pytest
from app.services.algorithm.constraints import check_feasibility
from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution


def test_infeasible_not_enough_questions(db, sample_questions):
    params = GenerationParams(
        title="Impossible Exam",
        type_distribution={
            "single_choice": TypeSpec(count=100, score_each=1.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
    )
    violations, suggestions = check_feasibility(sample_questions, params)
    assert len(violations) > 0
    assert any(v.constraint == "type_count" for v in violations)


def test_infeasible_score_mismatch(db, sample_questions):
    params = GenerationParams(
        title="Score Mismatch",
        type_distribution={
            "single_choice": TypeSpec(count=10, score_each=5.0),
            "multiple_choice": TypeSpec(count=5, score_each=20.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
    )
    violations, suggestions = check_feasibility(sample_questions, params)
    assert any(v.constraint == "total_score" for v in violations)


def test_infeasible_missing_knowledge_points(db, sample_questions, knowledge_points):
    params = GenerationParams(
        title="Missing KP",
        type_distribution={
            "single_choice": TypeSpec(count=20, score_each=2.0),
            "multiple_choice": TypeSpec(count=5, score_each=4.0),
            "true_false": TypeSpec(count=10, score_each=1.0),
            "fill_blank": TypeSpec(count=5, score_each=2.0),
            "short_answer": TypeSpec(count=2, score_each=10.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
        knowledge_point_ids=[9999],
    )
    violations, suggestions = check_feasibility(sample_questions, params)
    assert any(v.constraint == "coverage" for v in violations)


def test_infeasible_difficulty_distribution(db, sample_questions):
    params = GenerationParams(
        title="Hard Only",
        type_distribution={
            "single_choice": TypeSpec(count=20, score_each=2.0),
            "multiple_choice": TypeSpec(count=5, score_each=4.0),
            "true_false": TypeSpec(count=10, score_each=1.0),
            "fill_blank": TypeSpec(count=5, score_each=2.0),
            "short_answer": TypeSpec(count=2, score_each=10.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.0, medium=0.0, hard=1.0),
    )
    violations, suggestions = check_feasibility(sample_questions, params)
    assert any(v.constraint == "difficulty_distribution" for v in violations)


def test_feasible_params_no_violations(db, sample_questions, generation_params):
    violations, suggestions = check_feasibility(sample_questions, generation_params)
    assert len(violations) == 0


def test_violation_provides_suggestions(db, sample_questions):
    params = GenerationParams(
        title="Bad Params",
        type_distribution={
            "single_choice": TypeSpec(count=50, score_each=2.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
    )
    violations, suggestions = check_feasibility(sample_questions, params)
    assert len(suggestions) > 0
