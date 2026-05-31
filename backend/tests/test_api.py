import pytest


def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_knowledge_point(client):
    resp = client.post("/api/knowledge-points", json={"name": "电工基础", "description": "基础电学知识"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "电工基础"
    assert data["id"] > 0


def test_create_question(client):
    kp_resp = client.post("/api/knowledge-points", json={"name": "安全规范"})
    kp_id = kp_resp.json()["id"]

    resp = client.post("/api/questions", json={
        "question_type": "single_choice",
        "content": "电气设备的金属外壳必须接地的主要目的是什么？",
        "options": [
            {"label": "A", "text": "防止雷击"},
            {"label": "B", "text": "防止触电"},
            {"label": "C", "text": "防止过载"},
            {"label": "D", "text": "防止短路"},
        ],
        "answer": "B",
        "difficulty": 2,
        "score": 2.0,
        "knowledge_point_ids": [kp_id],
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["question_type"] == "single_choice"
    assert data["difficulty"] == 2
    assert len(data["knowledge_points"]) == 1


def test_list_questions_with_filter(client):
    client.post("/api/questions", json={
        "question_type": "single_choice",
        "content": "Q1",
        "answer": "A",
        "difficulty": 1,
        "score": 2.0,
    })
    client.post("/api/questions", json={
        "question_type": "true_false",
        "content": "Q2",
        "answer": "T",
        "difficulty": 3,
        "score": 1.0,
    })

    resp = client.get("/api/questions?question_type=single_choice")
    assert resp.status_code == 200
    data = resp.json()
    assert all(q["question_type"] == "single_choice" for q in data)


def test_generate_paper_infeasible(client):
    resp = client.post("/api/papers/generate", json={
        "title": "Impossible",
        "type_distribution": {
            "single_choice": {"count": 100, "score_each": 1.0},
        },
        "difficulty_distribution": {"easy": 0.3, "medium": 0.4, "hard": 0.3},
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["feasible"] is False
    assert len(data["violations"]) > 0


def test_full_paper_generation_flow(client, sample_questions, knowledge_points):
    resp = client.post("/api/papers/generate", json={
        "title": "Integration Test Paper",
        "type_distribution": {
            "single_choice": {"count": 20, "score_each": 2.0},
            "multiple_choice": {"count": 5, "score_each": 4.0},
            "true_false": {"count": 10, "score_each": 1.0},
            "fill_blank": {"count": 5, "score_each": 2.0},
            "short_answer": {"count": 2, "score_each": 10.0},
        },
        "difficulty_distribution": {"easy": 0.3, "medium": 0.4, "hard": 0.3},
        "difficulty_tolerance": 0.1,
        "knowledge_point_ids": [],
        "coverage_min_ratio": 0.8,
        "max_overlap_percent": 30,
        "compare_paper_ids": [],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["feasible"] is True
    assert data["paper"]["total_score"] == 100.0
    assert len(data["paper"]["questions"]) == 42
    assert data["paper"]["avg_difficulty"] is not None

    paper_id = data["paper"]["id"]
    resp = client.get(f"/api/papers/{paper_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == paper_id
