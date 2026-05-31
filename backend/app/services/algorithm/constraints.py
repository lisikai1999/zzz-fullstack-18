from dataclasses import dataclass

from app.models.question import Question
from app.schemas.paper import GenerationParams


@dataclass
class Violation:
    constraint: str
    message: str


def get_difficulty_band(difficulty: int) -> str:
    if difficulty <= 2:
        return "easy"
    elif difficulty == 3:
        return "medium"
    else:
        return "hard"


def check_feasibility(
    questions: list[Question],
    params: GenerationParams,
) -> tuple[list[Violation], list[str]]:
    violations = []
    suggestions = []

    total_needed = sum(spec.count for spec in params.type_distribution.values())
    expected_score = sum(spec.count * spec.score_each for spec in params.type_distribution.values())

    if abs(expected_score - 100) > 0.01:
        violations.append(Violation(
            constraint="total_score",
            message=f"Type distribution yields {expected_score:.1f} points, not 100",
        ))
        suggestions.append(f"Adjust score_each values so that total equals 100 (currently {expected_score:.1f})")

    for qtype, spec in params.type_distribution.items():
        available = [q for q in questions if q.question_type == qtype]
        if len(available) < spec.count:
            violations.append(Violation(
                constraint="type_count",
                message=f"Need {spec.count} '{qtype}' questions but only {len(available)} available",
            ))
            suggestions.append(f"Add more '{qtype}' questions to the bank or reduce count")

    easy_needed = round(params.difficulty_distribution.easy * total_needed)
    medium_needed = round(params.difficulty_distribution.medium * total_needed)
    hard_needed = round(params.difficulty_distribution.hard * total_needed)

    easy_available = len([q for q in questions if q.difficulty <= 2])
    medium_available = len([q for q in questions if q.difficulty == 3])
    hard_available = len([q for q in questions if q.difficulty >= 4])

    if easy_available < easy_needed:
        violations.append(Violation(
            constraint="difficulty_distribution",
            message=f"Need ~{easy_needed} easy questions, only {easy_available} available",
        ))
        suggestions.append(f"Reduce easy ratio to {easy_available / total_needed:.0%} or add more easy questions")

    if medium_available < medium_needed:
        violations.append(Violation(
            constraint="difficulty_distribution",
            message=f"Need ~{medium_needed} medium questions, only {medium_available} available",
        ))
        suggestions.append("Reduce medium ratio or add more difficulty-3 questions")

    if hard_available < hard_needed:
        violations.append(Violation(
            constraint="difficulty_distribution",
            message=f"Need ~{hard_needed} hard questions, only {hard_available} available",
        ))
        suggestions.append("Reduce hard ratio or add more difficulty 4-5 questions")

    if params.knowledge_point_ids:
        available_kp_ids: set[int] = set()
        for q in questions:
            for kp in q.knowledge_points:
                available_kp_ids.add(kp.id)
        missing = set(params.knowledge_point_ids) - available_kp_ids
        if missing:
            violations.append(Violation(
                constraint="coverage",
                message=f"Knowledge points {sorted(missing)} have no questions in the bank",
            ))
            suggestions.append("Add questions covering the missing knowledge points or remove them from requirements")

    return violations, suggestions
