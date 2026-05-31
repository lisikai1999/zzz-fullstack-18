import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models.question import Question, KnowledgePoint
from app.models.paper import Paper, PaperQuestion

TEST_DATABASE_URL = "sqlite:///./test_exam.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def knowledge_points(db):
    kps = []
    names = ["电工基础", "安全规范", "电路分析", "电机原理", "PLC编程", "仪表测量", "配电系统", "接地保护"]
    for name in names:
        kp = KnowledgePoint(name=name)
        db.add(kp)
        kps.append(kp)
    db.commit()
    for kp in kps:
        db.refresh(kp)
    return kps


@pytest.fixture
def sample_questions(db, knowledge_points):
    questions = []
    configs = [
        ("single_choice", 2, 2.0, [0, 1]),
        ("single_choice", 2, 2.0, [2, 3]),
        ("single_choice", 3, 2.0, [0, 2]),
        ("single_choice", 3, 2.0, [1, 4]),
        ("single_choice", 1, 2.0, [5, 6]),
        ("single_choice", 1, 2.0, [3, 7]),
        ("single_choice", 4, 2.0, [0, 1]),
        ("single_choice", 4, 2.0, [2, 5]),
        ("single_choice", 5, 2.0, [4, 6]),
        ("single_choice", 5, 2.0, [1, 3]),
        ("single_choice", 2, 2.0, [0, 7]),
        ("single_choice", 3, 2.0, [2, 4]),
        ("single_choice", 1, 2.0, [5, 6]),
        ("single_choice", 4, 2.0, [1, 3]),
        ("single_choice", 3, 2.0, [0, 6]),
        ("single_choice", 2, 2.0, [4, 7]),
        ("single_choice", 5, 2.0, [2, 3]),
        ("single_choice", 1, 2.0, [0, 5]),
        ("single_choice", 3, 2.0, [1, 7]),
        ("single_choice", 4, 2.0, [3, 6]),
        ("single_choice", 2, 2.0, [0, 4]),
        ("single_choice", 3, 2.0, [5, 7]),
        ("single_choice", 1, 2.0, [2, 6]),
        ("single_choice", 4, 2.0, [1, 4]),
        ("single_choice", 5, 2.0, [3, 7]),
        ("multiple_choice", 2, 4.0, [0, 1, 2]),
        ("multiple_choice", 3, 4.0, [3, 4, 5]),
        ("multiple_choice", 4, 4.0, [0, 6, 7]),
        ("multiple_choice", 3, 4.0, [1, 2, 4]),
        ("multiple_choice", 5, 4.0, [5, 6, 7]),
        ("multiple_choice", 2, 4.0, [0, 3, 5]),
        ("multiple_choice", 4, 4.0, [1, 4, 6]),
        ("multiple_choice", 1, 4.0, [2, 7, 0]),
        ("multiple_choice", 3, 4.0, [3, 5, 6]),
        ("multiple_choice", 5, 4.0, [1, 4, 7]),
        ("true_false", 1, 1.0, [0]),
        ("true_false", 2, 1.0, [1]),
        ("true_false", 3, 1.0, [2]),
        ("true_false", 3, 1.0, [3]),
        ("true_false", 4, 1.0, [4]),
        ("true_false", 2, 1.0, [5]),
        ("true_false", 1, 1.0, [6]),
        ("true_false", 3, 1.0, [7]),
        ("true_false", 4, 1.0, [0]),
        ("true_false", 5, 1.0, [1]),
        ("true_false", 2, 1.0, [2]),
        ("true_false", 1, 1.0, [3]),
        ("true_false", 3, 1.0, [4]),
        ("true_false", 4, 1.0, [5]),
        ("true_false", 2, 1.0, [6]),
        ("fill_blank", 2, 2.0, [0, 1]),
        ("fill_blank", 3, 2.0, [2, 3]),
        ("fill_blank", 4, 2.0, [4, 5]),
        ("fill_blank", 3, 2.0, [6, 7]),
        ("fill_blank", 5, 2.0, [0, 2]),
        ("fill_blank", 1, 2.0, [1, 4]),
        ("fill_blank", 2, 2.0, [3, 6]),
        ("fill_blank", 4, 2.0, [5, 7]),
        ("fill_blank", 3, 2.0, [0, 4]),
        ("fill_blank", 1, 2.0, [2, 6]),
        ("short_answer", 3, 10.0, [0, 1, 2, 3]),
        ("short_answer", 4, 10.0, [4, 5, 6, 7]),
        ("short_answer", 5, 10.0, [0, 2, 4, 6]),
        ("short_answer", 3, 10.0, [1, 3, 5, 7]),
        ("short_answer", 4, 10.0, [0, 3, 5, 7]),
    ]

    for i, (qtype, diff, score, kp_indices) in enumerate(configs):
        q = Question(
            question_type=qtype,
            content=f"Test question {i + 1} ({qtype}, difficulty {diff})",
            options=[{"label": "A", "text": "Option A"}, {"label": "B", "text": "Option B"}] if "choice" in qtype else None,
            answer="A",
            difficulty=diff,
            score=score,
            explanation="",
        )
        q.knowledge_points = [knowledge_points[idx] for idx in kp_indices]
        db.add(q)
        questions.append(q)

    db.commit()
    for q in questions:
        db.refresh(q)
    return questions


@pytest.fixture
def generation_params():
    from app.schemas.paper import GenerationParams, TypeSpec, DifficultyDistribution
    return GenerationParams(
        title="Test Exam",
        type_distribution={
            "single_choice": TypeSpec(count=20, score_each=2.0),
            "multiple_choice": TypeSpec(count=5, score_each=4.0),
            "true_false": TypeSpec(count=10, score_each=1.0),
            "fill_blank": TypeSpec(count=5, score_each=2.0),
            "short_answer": TypeSpec(count=2, score_each=10.0),
        },
        difficulty_distribution=DifficultyDistribution(easy=0.3, medium=0.4, hard=0.3),
        difficulty_tolerance=0.1,
        knowledge_point_ids=[],
        coverage_min_ratio=0.8,
        max_overlap_percent=30,
        compare_paper_ids=[],
    )
