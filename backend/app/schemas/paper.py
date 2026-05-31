from datetime import datetime
from pydantic import BaseModel, Field


class TypeSpec(BaseModel):
    count: int = Field(..., ge=0)
    score_each: float = Field(..., gt=0)


class DifficultyDistribution(BaseModel):
    easy: float = Field(..., ge=0, le=1)
    medium: float = Field(..., ge=0, le=1)
    hard: float = Field(..., ge=0, le=1)


class GenerationParams(BaseModel):
    title: str = "Untitled Exam"
    type_distribution: dict[str, TypeSpec]
    difficulty_distribution: DifficultyDistribution
    difficulty_tolerance: float = Field(0.05, ge=0, le=0.5)
    knowledge_point_ids: list[int] = []
    coverage_min_ratio: float = Field(0.8, ge=0, le=1)
    max_overlap_percent: float = Field(20, ge=0, le=100)
    compare_paper_ids: list[int] = []


class Violation(BaseModel):
    constraint: str
    message: str


class ConstraintSatisfaction(BaseModel):
    score_satisfied: bool
    type_count_satisfied: bool
    difficulty_distribution_satisfied: bool
    coverage_ratio: float
    overlap_percent: float


class PaperQuestionOut(BaseModel):
    id: int
    question_id: int
    sequence: int
    assigned_score: float
    question_type: str
    content: str
    options: list[dict] | None = None
    answer: str
    difficulty: int
    knowledge_points: list[str] = []

    model_config = {"from_attributes": True}


class PaperOut(BaseModel):
    id: int
    title: str
    total_score: float
    avg_difficulty: float | None
    discrimination: float | None
    questions: list[PaperQuestionOut] = []
    constraint_satisfaction: ConstraintSatisfaction | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PaperListOut(BaseModel):
    id: int
    title: str
    total_score: float
    avg_difficulty: float | None
    discrimination: float | None
    question_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerationResult(BaseModel):
    feasible: bool
    paper: PaperOut | None = None
    violations: list[Violation] = []
    suggestions: list[str] = []


class SwapRequest(BaseModel):
    old_question_id: int
    new_question_id: int


class SwapResponse(BaseModel):
    success: bool
    paper: PaperOut | None = None
    message: str = ""
