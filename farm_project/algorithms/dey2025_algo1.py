# algorithms/dey2025_algo1.py — Algorithm 1 (Dey et al., 2025)

from typing import List
from core.models import Instance, Solution
from .utils import build_neighbors
from .envy2025 import build_preferred_sets_from_top_t, cost_2025
from ._solvers.mincostflow import MinCostMaxFlow


def solve_dey2025_algo1(inst: Instance,
                         optimally_happy: bool = False) -> Solution:
    """
    Algorithm 1 de Dey et al. (2025).

    Cas particulier : chaque agent aime exactement UNE ressource (top-1).
    Résout un minimum-cost perfect matching via Min-Cost Max-Flow.

    Si optimally_happy=True : parmi les solutions à C2025 minimale,
    maximise le nombre d'agents qui reçoivent leur ressource préférée.
    """
    n     = inst.n
    neigh = build_neighbors(inst)

    fav = [inst.preferences[a][0] for a in range(n)]

    # w[a][h] = nombre de voisins de a dont la ressource favorite est h
    w = [[0] * n for _ in range(n)]
    for a in range(n):
        compteur = [0] * n
        for voisin in neigh[a]:
            compteur[fav[voisin]] += 1
        w[a] = compteur

    S    = 2 * n
    T    = 2 * n + 1
    mcmf = MinCostMaxFlow(2 * n + 2)

    for a in range(n):
        mcmf.add_edge(S, a, 1, 0)
    for h in range(n):
        mcmf.add_edge(n + h, T, 1, 0)

    multiplicateur = n + 1 if optimally_happy else 1

    for a in range(n):
        for h in range(n):
            base = w[a][h]
            if optimally_happy:
                cout = base * multiplicateur - (1 if h == fav[a] else 0)
            else:
                cout = base
            mcmf.add_edge(a, n + h, 1, cout)

    flot, _ = mcmf.min_cost_flow(S, T, n)

    if flot != n:
        raise RuntimeError("Algo1 : matching parfait introuvable.")

    allocation = [-1] * n
    for a in range(n):
        for ei in mcmf.adj[a]:
            v = mcmf.to[ei]
            if n <= v < 2 * n:
                rev_ei = mcmf.rev[ei]
                if mcmf.cap[rev_ei] > 0:
                    allocation[a] = v - n
                    break

    if -1 in allocation or len(set(allocation)) != n:
        raise RuntimeError("Algo1 : allocation invalide extraite du flot.")

    P         = build_preferred_sets_from_top_t(inst, t=1)
    cout_2025 = cost_2025(allocation, inst, P, neigh)
    return Solution(allocation=allocation, cost=cout_2025)
