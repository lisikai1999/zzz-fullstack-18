import math
import random
from collections import defaultdict

from app.models.question import Question
from app.schemas.paper import GenerationParams
from app.services.algorithm.fitness import compute_penalty


def build_initial_solution(
    questions: list[Question],
    params: GenerationParams,
) -> list[Question]:
    pool_by_type: dict[str, list[Question]] = defaultdict(list)
    for q in questions:
        pool_by_type[q.question_type].append(q)

    solution: list[Question] = []
    for qtype, spec in params.type_distribution.items():
        available = pool_by_type.get(qtype, [])
        count = min(spec.count, len(available))
        selected = random.sample(available, count)
        solution.extend(selected)

    return solution


def generate_neighbor(
    solution: list[Question],
    pool_by_type: dict[str, list[Question]],
) -> list[Question]:
    if not solution:
        return solution

    new_solution = solution.copy()
    idx = random.randint(0, len(solution) - 1)
    current_q = solution[idx]
    qtype = current_q.question_type

    solution_ids = {q.id for q in solution}
    candidates = [q for q in pool_by_type.get(qtype, []) if q.id not in solution_ids]

    if candidates:
        new_solution[idx] = random.choice(candidates)

    return new_solution


def simulated_annealing(
    questions: list[Question],
    params: GenerationParams,
    historical_qids: set[int] | None = None,
    t_initial: float = 100.0,
    t_min: float = 0.01,
    cooling_rate: float = 0.995,
    max_iterations: int = 10000,
) -> tuple[list[Question], float]:
    pool_by_type: dict[str, list[Question]] = defaultdict(list)
    for q in questions:
        pool_by_type[q.question_type].append(q)

    current = build_initial_solution(questions, params)
    current_penalty = compute_penalty(current, params, historical_qids)

    best = current
    best_penalty = current_penalty

    t = t_initial
    iteration = 0

    while t > t_min and iteration < max_iterations:
        neighbor = generate_neighbor(current, pool_by_type)
        neighbor_penalty = compute_penalty(neighbor, params, historical_qids)

        delta = neighbor_penalty - current_penalty

        if delta < 0 or random.random() < math.exp(-delta / max(t, 1e-10)):
            current = neighbor
            current_penalty = neighbor_penalty

            if current_penalty < best_penalty:
                best = current
                best_penalty = current_penalty

        if best_penalty == 0:
            break

        t *= cooling_rate
        iteration += 1

    return best, best_penalty
