# algorithms/envy2025.py

from typing import List, Set
from models import Instance


def build_preferred_sets_from_top_t(inst: Instance, t: int) -> List[Set[int]]:
    """P[a] = ensemble des top-t ressources de a."""
    return [set(prefs[:t]) for prefs in inst.preferences]


def cost_2025(allocation: List[int], inst: Instance,
              P: List[Set[int]], neigh: List[List[int]]) -> int:
    c = 0
    for a in range(inst.n):
        if allocation[a] in P[a]:
            continue
        for b in neigh[a]:
            if allocation[b] in P[a]:
                c += 1
                break
    return c
