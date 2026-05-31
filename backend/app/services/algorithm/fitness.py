from app.models.question import Question
from app.schemas.paper import GenerationParams
from app.services.algorithm.constraints import get_difficulty_band

W_SCORE = 10.0
W_TYPE = 8.0
W_DIFF = 5.0
W_COVERAGE = 4.0
W_OVERLAP = 6.0


def compute_penalty(
    solution: list[Question],
    params: GenerationParams,
    historical_qids: set[int] | None = None,
) -> float:
    if not solution:
        return float("inf")

    penalty = 0.0
    total_questions = len(solution)

    actual_score = sum(q.score for q in solution)
    penalty += abs(actual_score - 100) * W_SCORE

    for qtype, spec in params.type_distribution.items():
        actual_count = sum(1 for q in solution if q.question_type == qtype)
        penalty += abs(actual_count - spec.count) * W_TYPE

    if total_questions > 0:
        easy_ratio = sum(1 for q in solution if q.difficulty <= 2) / total_questions
        med_ratio = sum(1 for q in solution if q.difficulty == 3) / total_questions
        hard_ratio = sum(1 for q in solution if q.difficulty >= 4) / total_questions

        penalty += abs(easy_ratio - params.difficulty_distribution.easy) * W_DIFF * total_questions
        penalty += abs(med_ratio - params.difficulty_distribution.medium) * W_DIFF * total_questions
        penalty += abs(hard_ratio - params.difficulty_distribution.hard) * W_DIFF * total_questions

    if params.knowledge_point_ids:
        required_kps = set(params.knowledge_point_ids)
        covered_kps: set[int] = set()
        for q in solution:
            for kp in q.knowledge_points:
                covered_kps.add(kp.id)
        coverage = len(covered_kps & required_kps) / len(required_kps)
        if coverage < params.coverage_min_ratio:
            penalty += (params.coverage_min_ratio - coverage) * W_COVERAGE * total_questions

    if historical_qids and total_questions > 0:
        overlap = len({q.id for q in solution} & historical_qids) / total_questions
        max_overlap = params.max_overlap_percent / 100.0
        if overlap > max_overlap:
            penalty += (overlap - max_overlap) * W_OVERLAP * total_questions

    return penalty
