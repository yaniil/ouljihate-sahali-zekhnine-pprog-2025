# algorithms/dey2025_algo2.py — Algorithm 2 (Dey et al., 2025)

from typing import List, Set, Tuple, Optional
from core.models import Instance, Solution
from .utils import build_neighbors
from .envy2025 import build_preferred_sets_from_top_t, cost_2025
from ._solvers.bipartite_matching import hopcroft_karp


def _undirected_edges(inst: Instance) -> List[Tuple[int, int]]:
    seen  = set()
    edges = []
    for (a, b) in inst.conflicts:
        x, y = (a, b) if a < b else (b, a)
        if x != y and (x, y) not in seen:
            seen.add((x, y))
            edges.append((x, y))
    return edges


def solve_dey2025_algo2(inst: Instance,
                         t: int = 2,
                         optimally_happy: bool = False,
                         max_states: Optional[int] = None) -> Solution:
    """
    Algorithm 2 de Dey et al. (2025) — exact mais exponentiel.

    Paramètres :
      t             : taille des preferred-sets P_a (top-t)
      optimally_happy : parmi les solutions à C2025 minimale, maximiser les agents heureux
      max_states    : garde-fou (arrêt après X états explorés)
    """
    n     = inst.n
    H     = set(range(n))
    neigh = build_neighbors(inst)
    edges = _undirected_edges(inst)

    P          = build_preferred_sets_from_top_t(inst, t=t)
    neigh_list = [list(neigh[a]) for a in range(n)]

    best_envy  = n + 1
    best_happy = -1
    best_alloc = None
    states     = 0

    e_masks: List[int]      = [0] * n
    e_sets:  List[Set[int]] = [set() for _ in range(n)]

    def _build_e_sets():
        for a in range(n):
            s    = set()
            mask = e_masks[a]
            nb   = neigh_list[a]
            i    = 0
            while mask:
                if mask & 1:
                    s.add(nb[i])
                mask >>= 1
                i    += 1
            e_sets[a] = s

    def _rec(a_idx: int):
        nonlocal best_envy, best_happy, best_alloc, states

        if max_states is not None and states >= max_states:
            return

        if a_idx == n:
            _build_e_sets()

            non_env = [a for a in range(n) if len(e_sets[a]) == 0]
            m       = len(non_env)

            for c_mask in range(1 << m):
                states += 1
                if max_states is not None and states > max_states:
                    return

                C          = {non_env[i] for i in range(m) if (c_mask >> i) & 1}
                envy_guess = sum(1 for a in range(n) if len(e_sets[a]) != 0)
                if envy_guess > best_envy:
                    continue

                F = [set() for _ in range(n)]
                for a in range(n):
                    F[a] = set(P[a]) if a in C else set(H.difference(P[a]))

                for (a, ap) in edges:
                    if a in e_sets[ap]:
                        F[a].intersection_update(P[ap])
                    elif ap not in C:
                        F[a].difference_update(P[ap])

                    if ap in e_sets[a]:
                        F[ap].intersection_update(P[a])
                    elif a not in C:
                        F[ap].difference_update(P[a])

                    if not F[a] or not F[ap]:
                        break
                else:
                    adj        = [sorted(list(F[a])) for a in range(n)]
                    match_size, matchL = hopcroft_karp(adj, n_left=n, n_right=n)

                    if match_size == n:
                        alloc    = matchL[:]
                        envy_val = cost_2025(alloc, inst, P, neigh)

                        if envy_val < best_envy:
                            best_envy  = envy_val
                            best_alloc = alloc
                            best_happy = sum(1 for a in range(n) if alloc[a] in P[a])
                        elif envy_val == best_envy and optimally_happy:
                            happy = sum(1 for a in range(n) if alloc[a] in P[a])
                            if happy > best_happy:
                                best_happy = happy
                                best_alloc = alloc
            return

        deg = len(neigh_list[a_idx])
        for mask in range(1 << deg):
            e_masks[a_idx] = mask
            _rec(a_idx + 1)

    _rec(0)

    if best_alloc is None:
        raise RuntimeError("Algo2 : aucune allocation faisable trouvée.")

    return Solution(allocation=best_alloc, cost=best_envy)
