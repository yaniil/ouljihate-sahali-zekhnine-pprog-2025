# algorithms/envy2025.py — Métrique C2025 (Dey et al., 2025)

from typing import List, Set
from core.models import Instance


def build_preferred_sets_from_top_t(inst: Instance, t: int) -> List[Set[int]]:
    """P[a] = ensemble des top-t ressources préférées de l'agent a."""
    return [set(prefs[:t]) for prefs in inst.preferences]


def cost_2025(allocation: List[int],
              inst: Instance,
              P: List[Set[int]],
              neigh: List[List[int]]) -> int:
    """
    C2025(S) = nombre d'agents a tels que :
      - a n'a pas reçu une ressource dans P[a], ET
      - au moins un voisin b de a a reçu une ressource dans P[a].
    """
    c = 0
    for a in range(inst.n):
        if allocation[a] in P[a]:
            continue
        for b in neigh[a]:
            if allocation[b] in P[a]:
                c += 1
                break
    return c
