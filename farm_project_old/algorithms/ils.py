# algorithms/ils.py — Iterated Local Search (ILS)
"""
Principe :
  Quand LocalSearch est bloqué dans un optimum local, on "secoue"
  la solution avec quelques échanges aléatoires (kick), puis on relance.
  On garde la meilleure solution trouvée sur tous les redémarrages.

Complexité : O(restarts × ls_iter × n² × deg)
"""

import random
from core.models import Instance, Solution
from .utils import build_rank, build_neighbors, cost


# ─── Primitives internes ──────────────────────────────────────────────────────

def _local_search_pass(current, env, current_cost, rank, neigh, n,
                       max_iter: int = 200):
    """Une passe de recherche locale par échanges. Modifie current en place."""
    best_cost  = current_cost
    best_alloc = current[:]

    def _aff(i, j):
        s = {i, j}
        for b in neigh[i]: s.add(b)
        for b in neigh[j]: s.add(b)
        return s

    def _delta(i, j):
        s  = _aff(i, j)
        bf = sum(1 for a in s if env[a])
        current[i], current[j] = current[j], current[i]
        af = 0
        for a in s:
            p = rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]] < p:
                    af += 1
                    break
        current[i], current[j] = current[j], current[i]
        return af - bf

    def _apply(i, j):
        nonlocal current_cost
        s = _aff(i, j)
        current[i], current[j] = current[j], current[i]
        for a in s:
            p  = rank[a][current[a]]
            ne = any(rank[a][current[b]] < p for b in neigh[a])
            if ne != env[a]:
                current_cost += 1 if ne else -1
                env[a] = ne

    stag = 0
    lng  = 0
    for _ in range(max_iter):
        if best_cost == 0:
            break
        bp = []
        bg = 0
        for i in range(n):
            for j in range(i + 1, n):
                d = _delta(i, j)
                if -d > bg:
                    bg = -d
                    bp = [(i, j)]
                elif -d == bg and bg > 0:
                    bp.append((i, j))
        if bp:
            i, j = random.choice(bp)
            _apply(i, j)
            stag = 0
            lng  = 0
            if current_cost < best_cost:
                best_cost  = current_cost
                best_alloc = current[:]
        else:
            stag += 1
            lng  += 1
        if stag > 8:
            for i in range(n):
                for j in range(i + 1, n):
                    if _delta(i, j) <= 0:
                        _apply(i, j)
                        if current_cost < best_cost:
                            best_cost  = current_cost
                            best_alloc = current[:]
            stag = 0
        if lng > 4 * n:
            break

    return best_alloc, best_cost


def _kick(alloc, rank, neigh, n, strength):
    """Perturbation : 'strength' échanges aléatoires pour sortir de l'optimum local."""
    current = alloc[:]
    pairs   = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for (i, j) in random.sample(pairs, min(strength, len(pairs)))[:strength]:
        current[i], current[j] = current[j], current[i]
    env = [False] * n
    for a in range(n):
        p      = rank[a][current[a]]
        env[a] = any(rank[a][current[b]] < p for b in neigh[a])
    c = sum(1 for a in range(n) if env[a])
    return current, env, c


# ─── Interface publique ───────────────────────────────────────────────────────

def improve_allocation_ils(inst: Instance,
                            initial: Solution,
                            restarts: int = 12,
                            kick_strength: int = None,
                            ls_iter: int = 150,
                            seed: int = 42) -> Solution:
    """
    Iterated Local Search :
      1) LocalSearch → optimum local
      2) Kick (perturbation aléatoire)
      3) LocalSearch depuis la solution perturbée
      4) Répéter 'restarts' fois, garder le meilleur

    Paramètres :
      restarts      : nombre de redémarrages après kick
      kick_strength : nombre d'échanges pour la perturbation (défaut : n//5)
      ls_iter       : itérations max par passe de LocalSearch
      seed          : graine aléatoire
    """
    random.seed(seed)

    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    n     = inst.n

    if kick_strength is None:
        kick_strength = max(2, n // 5)

    # Initialisation
    current      = initial.allocation[:]
    env          = [False] * n
    for a in range(n):
        p      = rank[a][current[a]]
        env[a] = any(rank[a][current[b]] < p for b in neigh[a])
    current_cost = cost(current, inst, rank, neigh)

    # Première passe LS
    best_alloc, best_cost = _local_search_pass(
        current, env, current_cost, rank, neigh, n, ls_iter)

    # Restarts
    for _ in range(restarts):
        if best_cost == 0:
            break
        kicked, env2, kicked_cost = _kick(best_alloc, rank, neigh, n, kick_strength)
        new_alloc, new_cost = _local_search_pass(
            kicked, env2, kicked_cost, rank, neigh, n, ls_iter)
        if new_cost < best_cost:
            best_cost  = new_cost
            best_alloc = new_alloc[:]

    # Coût recalculé (évite tout décalage du tracker incrémental)
    true_cost = cost(best_alloc, inst, rank, neigh)
    return Solution(allocation=best_alloc, cost=true_cost)
