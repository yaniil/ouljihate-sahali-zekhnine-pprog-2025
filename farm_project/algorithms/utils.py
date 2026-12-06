# algorithms/utils.py

from typing import List
from core.models import Instance


def build_rank(inst: Instance) -> List[List[int]]:
    """rank[a][res] = position de res dans les préférences de a (0 = meilleur)."""
    n    = inst.n
    rank = [[0] * n for _ in range(n)]
    for a in range(n):
        for pos, res in enumerate(inst.preferences[a]):
            rank[a][res] = pos
    return rank


def build_neighbors(inst: Instance) -> List[List[int]]:
    """neigh[a] = liste des rivaux directs de a."""
    neigh = [[] for _ in range(inst.n)]
    for (a, b) in inst.conflicts:
        neigh[a].append(b)
    return neigh


def cost(allocation: List[int],
         inst: Instance,
         rank: List[List[int]],
         neigh: List[List[int]]) -> int:
    """C(S) = nombre d'agents en tension."""
    c = 0
    for a in range(inst.n):
        pos_a = rank[a][allocation[a]]
        for b in neigh[a]:
            if rank[a][allocation[b]] < pos_a:
                c += 1
                break
    return c
