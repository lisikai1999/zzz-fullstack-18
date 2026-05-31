from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Table, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base

question_knowledge_points = Table(
    "question_knowledge_points",
    Base.metadata,
    Column("question_id", Integer, ForeignKey("questions.id", ondelete="CASCADE"), primary_key=True),
    Column("knowledge_point_id", Integer, ForeignKey("knowledge_points.id", ondelete="CASCADE"), primary_key=True),
)


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    questions = relationship("Question", secondary=question_knowledge_points, back_populates="knowledge_points")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_type = Column(String(20), nullable=False, index=True)
    content = Column(Text, nullable=False)
    options = Column(JSON, nullable=True)
    answer = Column(Text, nullable=False)
    difficulty = Column(Integer, nullable=False, index=True)
    score = Column(Float, nullable=False)
    explanation = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    knowledge_points = relationship("KnowledgePoint", secondary=question_knowledge_points, back_populates="questions")
