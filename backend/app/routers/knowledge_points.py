from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.question import KnowledgePoint
from app.schemas.question import KnowledgePointCreate, KnowledgePointOut

router = APIRouter()


@router.get("", response_model=list[KnowledgePointOut])
def list_knowledge_points(db: Session = Depends(get_db)):
    return db.query(KnowledgePoint).order_by(KnowledgePoint.id).all()


@router.post("", response_model=KnowledgePointOut, status_code=201)
def create_knowledge_point(data: KnowledgePointCreate, db: Session = Depends(get_db)):
    existing = db.query(KnowledgePoint).filter(KnowledgePoint.name == data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Knowledge point with this name already exists")
    kp = KnowledgePoint(name=data.name, description=data.description)
    db.add(kp)
    db.commit()
    db.refresh(kp)
    return kp


@router.put("/{kp_id}", response_model=KnowledgePointOut)
def update_knowledge_point(kp_id: int, data: KnowledgePointCreate, db: Session = Depends(get_db)):
    kp = db.query(KnowledgePoint).filter(KnowledgePoint.id == kp_id).first()
    if not kp:
        raise HTTPException(status_code=404, detail="Knowledge point not found")
    kp.name = data.name
    kp.description = data.description
    db.commit()
    db.refresh(kp)
    return kp


@router.delete("/{kp_id}", status_code=204)
def delete_knowledge_point(kp_id: int, db: Session = Depends(get_db)):
    kp = db.query(KnowledgePoint).filter(KnowledgePoint.id == kp_id).first()
    if not kp:
        raise HTTPException(status_code=404, detail="Knowledge point not found")
    db.delete(kp)
    db.commit()
