from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.question import Question, KnowledgePoint, question_knowledge_points
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionOut

router = APIRouter()


@router.get("", response_model=list[QuestionOut])
def list_questions(
    question_type: str | None = None,
    difficulty: int | None = None,
    knowledge_point_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Question).options(joinedload(Question.knowledge_points))
    if question_type:
        query = query.filter(Question.question_type == question_type)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)
    if knowledge_point_id:
        query = query.join(Question.knowledge_points).filter(KnowledgePoint.id == knowledge_point_id)
    query = query.order_by(Question.id.desc())
    questions = query.offset((page - 1) * page_size).limit(page_size).all()
    return questions


@router.get("/count")
def count_questions(
    question_type: str | None = None,
    difficulty: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Question)
    if question_type:
        query = query.filter(Question.question_type == question_type)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)
    return {"count": query.count()}


@router.get("/{question_id}", response_model=QuestionOut)
def get_question(question_id: int, db: Session = Depends(get_db)):
    q = db.query(Question).options(joinedload(Question.knowledge_points)).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return q


@router.post("", response_model=QuestionOut, status_code=201)
def create_question(data: QuestionCreate, db: Session = Depends(get_db)):
    kp_ids = data.knowledge_point_ids
    q = Question(
        question_type=data.question_type,
        content=data.content,
        options=data.options,
        answer=data.answer,
        difficulty=data.difficulty,
        score=data.score,
        explanation=data.explanation,
    )
    if kp_ids:
        kps = db.query(KnowledgePoint).filter(KnowledgePoint.id.in_(kp_ids)).all()
        q.knowledge_points = kps
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


@router.put("/{question_id}", response_model=QuestionOut)
def update_question(question_id: int, data: QuestionUpdate, db: Session = Depends(get_db)):
    q = db.query(Question).options(joinedload(Question.knowledge_points)).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    update_data = data.model_dump(exclude_unset=True)
    kp_ids = update_data.pop("knowledge_point_ids", None)
    for key, value in update_data.items():
        setattr(q, key, value)
    if kp_ids is not None:
        kps = db.query(KnowledgePoint).filter(KnowledgePoint.id.in_(kp_ids)).all()
        q.knowledge_points = kps
    db.commit()
    db.refresh(q)
    return q


@router.delete("/{question_id}", status_code=204)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    db.delete(q)
    db.commit()
