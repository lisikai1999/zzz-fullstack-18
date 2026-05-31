from app.models.question import Question


def calculate_avg_difficulty(questions: list[Question]) -> float:
    total_weight = sum(q.score for q in questions)
    if total_weight == 0:
        return 0.0
    return sum(q.difficulty * q.score for q in questions) / total_weight


def calculate_discrimination(questions: list[Question]) -> float:
    n = len(questions)
    if n == 0:
        return 0.0
    difficulties = [q.difficulty for q in questions]
    avg = sum(difficulties) / n
    variance = sum((d - avg) ** 2 for d in difficulties) / n
    max_variance = 4.0
    return min(variance / max_variance, 1.0)
