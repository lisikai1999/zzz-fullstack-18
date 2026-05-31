from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    total_score = Column(Float, nullable=False)
    avg_difficulty = Column(Float, nullable=True)
    discrimination = Column(Float, nullable=True)
    generation_params = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    questions = relationship("PaperQuestion", back_populates="paper", cascade="all, delete-orphan")


class PaperQuestion(Base):
    __tablename__ = "paper_questions"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    sequence = Column(Integer, nullable=False)
    assigned_score = Column(Float, nullable=False)

    paper = relationship("Paper", back_populates="questions")
    question = relationship("Question")
