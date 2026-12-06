# algorithms/greedy.py

from core.models import Instance, Solution
from .utils import build_rank, build_neighbors, cost


def greedy_allocation(inst: Instance) -> Solution:
    """
    Serial Dictatorship ordre fixe (0..n-1) :
    chaque agent prend sa ressource préférée encore disponible.
    """
    n          = inst.n
    allocation = [-1] * n
    used       = set()

    for a in range(n):
        for res in inst.preferences[a]:
            if res not in used:
                allocation[a] = res
                used.add(res)
                break

    if -1 in allocation:
        raise RuntimeError("Glouton : un agent n'a pas pu être attribué.")
    if len(set(allocation)) != n:
        raise RuntimeError("Glouton : allocation non bijective.")

    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    return Solution(allocation=allocation, cost=cost(allocation, inst, rank, neigh))
