# algorithms/literature.py — SD et RSD

import random
from typing import List, Optional

from core.models import Instance, Solution
from .utils import build_rank, build_neighbors, cost


def serial_dictatorship(inst: Instance, order: List[int]) -> Solution:
    """
    Serial Dictatorship (SD) :
    chaque agent choisit sa meilleure ressource disponible selon l'ordre donné.
    """
    n          = inst.n
    allocation = [-1] * n
    available  = set(range(n))

    for a in order:
        for res in inst.preferences[a]:
            if res in available:
                allocation[a] = res
                available.remove(res)
                break

    if -1 in allocation or len(set(allocation)) != n:
        raise RuntimeError("SD : allocation invalide.")

    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    return Solution(allocation=allocation, cost=cost(allocation, inst, rank, neigh))


def random_serial_dictatorship(inst: Instance,
                                trials: int = 200,
                                seed: Optional[int] = None) -> Solution:
    """
    Random Serial Dictatorship (RSD) — best-of-trials.
    Lance SD sur 'trials' ordres aléatoires, retourne la meilleure solution.
    """
    if seed is not None:
        random.seed(seed)

    n        = inst.n
    best_sol = None
    base     = list(range(n))

    for _ in range(trials):
        random.shuffle(base)
        sol = serial_dictatorship(inst, base)
        if best_sol is None or sol.cost < best_sol.cost:
            best_sol = sol
            if best_sol.cost == 0:
                break

    return best_sol
