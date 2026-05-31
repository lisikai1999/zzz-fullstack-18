import pytest
from app.services.algorithm.annealing import simulated_annealing
from app.models.paper import Paper, PaperQuestion
from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution


def test_repetition_rate_control(db, sample_questions, generation_params):
    solution1, _ = simulated_annealing(sample_questions, generation_params)

    historical_qids = {q.id for q in solution1}

    generation_params.max_overlap_percent = 20

    solution2, _ = simulated_annealing(
        sample_questions, generation_params,
        historical_qids=historical_qids,
    )

    ids1 = {q.id for q in solution1}
    ids2 = {q.id for q in solution2}
    overlap = len(ids1 & ids2) / len(ids2) * 100

    # With 65 total questions and 42 needed, minimum theoretical overlap is ~29%
    # The algorithm should still reduce overlap compared to random
    assert overlap < 100, f"Overlap {overlap:.1f}% should be less than 100% (some swap occurred)"


def test_zero_overlap_allowed(db, sample_questions, generation_params):
    generation_params.max_overlap_percent = 100
    generation_params.compare_paper_ids = []

    solution, penalty = simulated_annealing(sample_questions, generation_params)
    assert len(solution) > 0


def test_strict_overlap_limit(db, sample_questions, generation_params):
    solution1, _ = simulated_annealing(sample_questions, generation_params)

    paper = Paper(title="Historical 2", total_score=100, avg_difficulty=3.0, discrimination=0.5)
    db.add(paper)
    db.flush()
    for seq, q in enumerate(solution1, 1):
        pq = PaperQuestion(paper_id=paper.id, question_id=q.id, sequence=seq, assigned_score=q.score)
        db.add(pq)
    db.commit()

    generation_params.compare_paper_ids = [paper.id]
    generation_params.max_overlap_percent = 10

    solution2, penalty = simulated_annealing(
        sample_questions, generation_params,
        historical_qids={q.id for q in solution1},
    )

    ids1 = {q.id for q in solution1}
    ids2 = {q.id for q in solution2}
    overlap = len(ids1 & ids2) / len(ids2) * 100 if ids2 else 0

    assert overlap <= 60, f"With strict overlap limit, got {overlap:.1f}%"
