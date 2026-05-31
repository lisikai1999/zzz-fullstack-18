from sqlalchemy.orm import Session, joinedload

from app.models.question import Question
from app.models.paper import Paper, PaperQuestion
from app.schemas.paper import (
    GenerationParams,
    GenerationResult,
    PaperOut,
    PaperQuestionOut,
    ConstraintSatisfaction,
    Violation as ViolationSchema,
)
from app.services.algorithm.constraints import check_feasibility
from app.services.algorithm.annealing import simulated_annealing
from app.services.algorithm.fitness import compute_penalty
from app.services.algorithm.metrics import calculate_avg_difficulty, calculate_discrimination


def get_historical_question_ids(db: Session, paper_ids: list[int]) -> set[int]:
    if not paper_ids:
        return set()
    pqs = db.query(PaperQuestion.question_id).filter(PaperQuestion.paper_id.in_(paper_ids)).all()
    return {pq[0] for pq in pqs}


def generate_paper(db: Session, params: GenerationParams) -> GenerationResult:
    questions = db.query(Question).options(joinedload(Question.knowledge_points)).all()

    violations, suggestions = check_feasibility(questions, params)
    if violations:
        return GenerationResult(
            feasible=False,
            violations=[ViolationSchema(constraint=v.constraint, message=v.message) for v in violations],
            suggestions=suggestions,
        )

    historical_qids = get_historical_question_ids(db, params.compare_paper_ids)

    best_solution, best_penalty = simulated_annealing(
        questions=questions,
        params=params,
        historical_qids=historical_qids,
    )

    if not best_solution:
        return GenerationResult(
            feasible=False,
            violations=[ViolationSchema(constraint="algorithm", message="Algorithm failed to produce any solution")],
            suggestions=["Try relaxing constraints"],
        )

    avg_diff = calculate_avg_difficulty(best_solution)
    discrimination = calculate_discrimination(best_solution)
    total_score = sum(q.score for q in best_solution)

    paper = Paper(
        title=params.title,
        total_score=total_score,
        avg_difficulty=round(avg_diff, 2),
        discrimination=round(discrimination, 3),
        generation_params=params.model_dump(),
    )
    db.add(paper)
    db.flush()

    for seq, q in enumerate(best_solution, 1):
        pq = PaperQuestion(
            paper_id=paper.id,
            question_id=q.id,
            sequence=seq,
            assigned_score=q.score,
        )
        db.add(pq)

    db.commit()
    db.refresh(paper)

    paper_out = build_paper_out(db, paper, params, historical_qids)
    return GenerationResult(feasible=True, paper=paper_out)


def build_paper_out(
    db: Session, paper: Paper, params: GenerationParams | None = None, historical_qids: set[int] | None = None
) -> PaperOut:
    pqs = (
        db.query(PaperQuestion)
        .filter(PaperQuestion.paper_id == paper.id)
        .order_by(PaperQuestion.sequence)
        .all()
    )

    question_ids = [pq.question_id for pq in pqs]
    questions = db.query(Question).options(joinedload(Question.knowledge_points)).filter(Question.id.in_(question_ids)).all()
    q_map = {q.id: q for q in questions}

    paper_questions_out = []
    for pq in pqs:
        q = q_map.get(pq.question_id)
        if q:
            paper_questions_out.append(PaperQuestionOut(
                id=pq.id,
                question_id=q.id,
                sequence=pq.sequence,
                assigned_score=pq.assigned_score,
                question_type=q.question_type,
                content=q.content,
                options=q.options,
                answer=q.answer,
                difficulty=q.difficulty,
                knowledge_points=[kp.name for kp in q.knowledge_points],
            ))

    constraint_sat = None
    if params:
        solution_questions = [q_map[pq.question_id] for pq in pqs if pq.question_id in q_map]
        total_q = len(solution_questions)

        score_ok = abs(paper.total_score - 100) < 0.01
        type_ok = all(
            sum(1 for q in solution_questions if q.question_type == qtype) == spec.count
            for qtype, spec in params.type_distribution.items()
        )

        if total_q > 0:
            easy_r = sum(1 for q in solution_questions if q.difficulty <= 2) / total_q
            med_r = sum(1 for q in solution_questions if q.difficulty == 3) / total_q
            hard_r = sum(1 for q in solution_questions if q.difficulty >= 4) / total_q
            tol = params.difficulty_tolerance
            diff_ok = (
                abs(easy_r - params.difficulty_distribution.easy) <= tol
                and abs(med_r - params.difficulty_distribution.medium) <= tol
                and abs(hard_r - params.difficulty_distribution.hard) <= tol
            )
        else:
            diff_ok = False

        if params.knowledge_point_ids:
            required = set(params.knowledge_point_ids)
            covered: set[int] = set()
            for q in solution_questions:
                for kp in q.knowledge_points:
                    covered.add(kp.id)
            coverage_ratio = len(covered & required) / len(required)
        else:
            coverage_ratio = 1.0

        if historical_qids and total_q > 0:
            overlap_pct = len({q.id for q in solution_questions} & historical_qids) / total_q * 100
        else:
            overlap_pct = 0.0

        constraint_sat = ConstraintSatisfaction(
            score_satisfied=score_ok,
            type_count_satisfied=type_ok,
            difficulty_distribution_satisfied=diff_ok,
            coverage_ratio=round(coverage_ratio, 3),
            overlap_percent=round(overlap_pct, 1),
        )

    return PaperOut(
        id=paper.id,
        title=paper.title,
        total_score=paper.total_score,
        avg_difficulty=paper.avg_difficulty,
        discrimination=paper.discrimination,
        questions=paper_questions_out,
        constraint_satisfaction=constraint_sat,
        created_at=paper.created_at,
    )
