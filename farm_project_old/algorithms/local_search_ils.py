"""
local_search_ils.py — Iterated Local Search (ILS)

Principe en une phrase :
  Quand LocalSearch est bloqué dans un optimum local, on "secoue"
  la solution avec quelques échanges aléatoires, puis on relance.
  On garde la meilleure solution trouvée sur tous les redémarrages.

Complexité : O(restarts × k × n² × deg)
"""

import random
from typing import List, Tuple


def _cost(alloc, rank, neigh, n):
    c = 0
    for a in range(n):
        p = rank[a][alloc[a]]
        for b in neigh[a]:
            if rank[a][alloc[b]] < p:
                c += 1; break
    return c


def _local_search(current, env, current_cost, rank, neigh, n,
                  max_iter=200, seed=None):
    """Une passe de recherche locale par échanges. Modifie current en place."""
    if seed is not None:
        random.seed(seed)

    best_cost = current_cost
    best_alloc = current[:]

    def affected(i, j):
        s = {i, j}
        for b in neigh[i]: s.add(b)
        for b in neigh[j]: s.add(b)
        return s

    def delta(i, j):
        aff = affected(i, j)
        before = sum(1 for a in aff if env[a])
        current[i], current[j] = current[j], current[i]
        after = 0
        for a in aff:
            p = rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]] < p: after += 1; break
        current[i], current[j] = current[j], current[i]
        return after - before

    def apply_swap(i, j):
        nonlocal current_cost
        aff = affected(i, j)
        current[i], current[j] = current[j], current[i]
        for a in aff:
            p = rank[a][current[a]]
            ne = any(rank[a][current[b]] < p for b in neigh[a])
            if ne != env[a]:
                current_cost += 1 if ne else -1
                env[a] = ne

    stag = 0; lng = 0
    for _ in range(max_iter):
        if best_cost == 0: break
        bp = []; bg = 0
        for i in range(n):
            for j in range(i+1, n):
                d = delta(i, j)
                if -d > bg: bg = -d; bp = [(i, j)]
                elif -d == bg and bg > 0: bp.append((i, j))
        if bp:
            i, j = random.choice(bp)
            apply_swap(i, j)
            stag = 0; lng = 0
            if current_cost < best_cost:
                best_cost = current_cost
                best_alloc = current[:]
        else:
            stag += 1; lng += 1
        if stag > 8:
            for i in range(n):
                for j in range(i+1, n):
                    if delta(i, j) <= 0:
                        apply_swap(i, j)
                        if current_cost < best_cost:
                            best_cost = current_cost
                            best_alloc = current[:]
            stag = 0
        if lng > 4*n: break

    return best_alloc, best_cost


def _kick(alloc, env, rank, neigh, n, strength):
    """
    Perturbation : strength échanges aléatoires pour sortir de l'optimum local.
    On recalcule env après.
    """
    current = alloc[:]
    pairs = random.sample(
        [(i, j) for i in range(n) for j in range(i+1, n)],
        min(strength, n*(n-1)//2)
    )
    for (i, j) in pairs[:strength]:
        current[i], current[j] = current[j], current[i]

    # Recalcul env
    for a in range(n):
        p = rank[a][current[a]]
        env[a] = any(rank[a][current[b]] < p for b in neigh[a])

    c = _cost(current, rank, neigh, n)
    return current, c


def ils(prefs, n, rank, neigh, initial_alloc,
        restarts=12, kick_strength=None, ls_iter=150, seed=42):
    """
    Iterated Local Search :
      1) LocalSearch → optimum local
      2) Kick (perturbation aléatoire)
      3) LocalSearch depuis la solution perturbée
      4) Répéter restarts fois, garder le meilleur

    Paramètres :
      restarts      : nombre de redémarrages après kick (défaut 12)
      kick_strength : nombre d'échanges aléatoires pour la perturbation
                      (défaut : n//5)
      ls_iter       : itérations max par passe de LocalSearch
    """
    random.seed(seed)
    if kick_strength is None:
        kick_strength = max(2, n // 5)

    # Initialisation
    current = initial_alloc[:]
    env = [False] * n
    for a in range(n):
        p = rank[a][current[a]]
        env[a] = any(rank[a][current[b]] < p for b in neigh[a])
    current_cost = _cost(current, rank, neigh, n)

    # Première passe LS
    best_alloc, best_cost = _local_search(
        current, env, current_cost, rank, neigh, n, ls_iter)

    print(f"  ILS départ : C={best_cost}")

    for r in range(restarts):
        if best_cost == 0: break

        # Kick depuis le meilleur connu
        kicked, kicked_cost = _kick(best_alloc[:], [False]*n,
                                     rank, neigh, n, kick_strength)
        env2 = [False]*n
        for a in range(n):
            p = rank[a][kicked[a]]
            env2[a] = any(rank[a][kicked[b]] < p for b in neigh[a])

        # LS depuis la solution secouée
        new_alloc, new_cost = _local_search(
            kicked, env2, kicked_cost, rank, neigh, n, ls_iter)

        if new_cost < best_cost:
            best_cost = new_cost
            best_alloc = new_alloc[:]
            print(f"  ILS restart {r+1}/{restarts} → amélioration C={best_cost}")
        else:
            print(f"  ILS restart {r+1}/{restarts} → C={new_cost} (meilleur={best_cost})")

    return best_alloc, best_cost
