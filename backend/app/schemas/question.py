from datetime import datetime
from pydantic import BaseModel, Field


class KnowledgePointBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: str = ""


class KnowledgePointCreate(KnowledgePointBase):
    pass


class KnowledgePointOut(KnowledgePointBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class QuestionBase(BaseModel):
    question_type: str = Field(..., pattern="^(single_choice|multiple_choice|true_false|fill_blank|short_answer)$")
    content: str
    options: list[dict] | None = None
    answer: str
    difficulty: int = Field(..., ge=1, le=5)
    score: float = Field(..., gt=0)
    explanation: str = ""


class QuestionCreate(QuestionBase):
    knowledge_point_ids: list[int] = []


class QuestionUpdate(BaseModel):
    question_type: str | None = None
    content: str | None = None
    options: list[dict] | None = None
    answer: str | None = None
    difficulty: int | None = Field(None, ge=1, le=5)
    score: float | None = Field(None, gt=0)
    explanation: str | None = None
    knowledge_point_ids: list[int] | None = None


class QuestionOut(QuestionBase):
    id: int
    knowledge_points: list[KnowledgePointOut] = []
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
