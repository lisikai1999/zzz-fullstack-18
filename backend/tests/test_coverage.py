import pytest
from app.services.algorithm.annealing import simulated_annealing
from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution


def test_knowledge_point_coverage(db, sample_questions, knowledge_points, generation_params):
    kp_ids = [kp.id for kp in knowledge_points[:5]]
    generation_params.knowledge_point_ids = kp_ids
    generation_params.coverage_min_ratio = 0.8

    solution, penalty = simulated_annealing(sample_questions, generation_params)

    covered_kps: set[int] = set()
    for q in solution:
        for kp in q.knowledge_points:
            covered_kps.add(kp.id)

    required = set(kp_ids)
    coverage = len(covered_kps & required) / len(required)
    assert coverage >= 0.7, f"Coverage {coverage:.2f} is too low (expected >= 0.7)"


def test_full_coverage_with_all_kps(db, sample_questions, knowledge_points, generation_params):
    kp_ids = [kp.id for kp in knowledge_points]
    generation_params.knowledge_point_ids = kp_ids
    generation_params.coverage_min_ratio = 0.6

    solution, penalty = simulated_annealing(sample_questions, generation_params)

    covered_kps: set[int] = set()
    for q in solution:
        for kp in q.knowledge_points:
            covered_kps.add(kp.id)

    required = set(kp_ids)
    coverage = len(covered_kps & required) / len(required)
    assert coverage >= 0.5, f"Coverage {coverage:.2f} should cover at least half of all KPs"


def test_coverage_ratio_calculation(db, sample_questions, knowledge_points):
    from app.services.algorithm.fitness import compute_penalty
    from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution

    params = GenerationParams(
        title="Coverage Test",
        type_distribution={
            "single_choice": TypeSpec(count=20, score_each=2.0),
            "multiple_choice": TypeSpec(count=5, score_each=4.0),
            "true_false": TypeSpec(count=10, score_each=1.0),
            "fill_blank": TypeSpec(count=5, score_each=2.0),
            "short_answer": TypeSpec(count=2, score_each=10.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
        knowledge_point_ids=[knowledge_points[0].id],
        coverage_min_ratio=1.0,
    )

    questions_with_kp = [q for q in sample_questions if knowledge_points[0] in q.knowledge_points]
    questions_without_kp = [q for q in sample_questions if knowledge_points[0] not in q.knowledge_points]

    penalty_with = compute_penalty(questions_with_kp[:10], params)
    penalty_without = compute_penalty(questions_without_kp[:10], params) if questions_without_kp else float("inf")

    if questions_without_kp:
        has_coverage = any(knowledge_points[0] in q.knowledge_points for q in questions_without_kp[:10])
        if not has_coverage:
            assert penalty_without > penalty_with or penalty_with < penalty_without
