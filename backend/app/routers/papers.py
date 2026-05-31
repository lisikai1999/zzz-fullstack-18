from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.paper import Paper, PaperQuestion
from app.models.question import Question
from app.schemas.paper import (
    GenerationParams,
    GenerationResult,
    PaperOut,
    PaperListOut,
    SwapRequest,
    SwapResponse,
)
from app.schemas.question import QuestionOut
from app.services.paper_service import generate_paper, build_paper_out
from app.services.algorithm.metrics import calculate_avg_difficulty, calculate_discrimination

router = APIRouter()


@router.post("/generate", response_model=GenerationResult)
def generate(params: GenerationParams, db: Session = Depends(get_db)):
    return generate_paper(db, params)


@router.get("", response_model=list[PaperListOut])
def list_papers(db: Session = Depends(get_db)):
    papers = db.query(Paper).order_by(Paper.id.desc()).all()
    result = []
    for p in papers:
        count = db.query(PaperQuestion).filter(PaperQuestion.paper_id == p.id).count()
        result.append(PaperListOut(
            id=p.id,
            title=p.title,
            total_score=p.total_score,
            avg_difficulty=p.avg_difficulty,
            discrimination=p.discrimination,
            question_count=count,
            created_at=p.created_at,
        ))
    return result


@router.get("/{paper_id}", response_model=PaperOut)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    params = None
    if paper.generation_params:
        params = GenerationParams(**paper.generation_params)

    return build_paper_out(db, paper, params)


@router.delete("/{paper_id}", status_code=204)
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    db.delete(paper)
    db.commit()


@router.post("/{paper_id}/swap", response_model=SwapResponse)
def swap_question(paper_id: int, req: SwapRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    pq = (
        db.query(PaperQuestion)
        .filter(PaperQuestion.paper_id == paper_id, PaperQuestion.question_id == req.old_question_id)
        .first()
    )
    if not pq:
        raise HTTPException(status_code=404, detail="Question not found in this paper")

    new_q = db.query(Question).filter(Question.id == req.new_question_id).first()
    if not new_q:
        raise HTTPException(status_code=404, detail="New question not found")

    pq.question_id = new_q.id
    pq.assigned_score = new_q.score

    all_pqs = db.query(PaperQuestion).filter(PaperQuestion.paper_id == paper_id).all()
    q_ids = [p.question_id for p in all_pqs]
    all_questions = db.query(Question).options(joinedload(Question.knowledge_points)).filter(Question.id.in_(q_ids)).all()

    paper.total_score = sum(p.assigned_score for p in all_pqs)
    paper.avg_difficulty = round(calculate_avg_difficulty(all_questions), 2)
    paper.discrimination = round(calculate_discrimination(all_questions), 3)

    db.commit()
    db.refresh(paper)

    params = None
    if paper.generation_params:
        params = GenerationParams(**paper.generation_params)

    paper_out = build_paper_out(db, paper, params)
    return SwapResponse(success=True, paper=paper_out)


@router.get("/{paper_id}/candidates", response_model=list[QuestionOut])
def get_candidates(
    paper_id: int,
    question_type: str = Query(...),
    db: Session = Depends(get_db),
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    existing_ids = [
        pq.question_id
        for pq in db.query(PaperQuestion).filter(PaperQuestion.paper_id == paper_id).all()
    ]

    candidates = (
        db.query(Question)
        .options(joinedload(Question.knowledge_points))
        .filter(Question.question_type == question_type, Question.id.notin_(existing_ids))
        .limit(50)
        .all()
    )
    return candidates
