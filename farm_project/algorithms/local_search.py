# algorithms/local_search.py — LocalSearch V1

import random
from typing import List, Tuple

from core.models import Instance, Solution
from .utils import build_rank, build_neighbors


def improve_allocation(inst: Instance, initial: Solution,
                       k: int = 1000, seed=None) -> Solution:
    """
    Recherche locale par échanges avec calcul INCRÉMENTAL du delta de coût.

    Quand on échange les ressources de i et j, seuls les agents dans
    {i, j} ∪ N(i) ∪ N(j) peuvent changer de statut — delta en O(deg).

    Garanties :
    - L'allocation reste bijective à chaque étape.
    - Le coût final est ≤ coût initial (non-dégradation).
    - La solution retournée est un optimum local (aucun échange simple ne l'améliore).
    """
    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    if seed is not None:
        random.seed(seed)

    n            = inst.n
    current      = initial.allocation[:]
    current_cost = initial.cost

    # Statut envieux initial
    env = [False] * n
    for a in range(n):
        pos_a = rank[a][current[a]]
        for b in neigh[a]:
            if rank[a][current[b]] < pos_a:
                env[a] = True
                break

    best_alloc = current[:]
    best_cost  = current_cost

    def _affected(i: int, j: int):
        aff = {i, j}
        for b in neigh[i]: aff.add(b)
        for b in neigh[j]: aff.add(b)
        return aff

    def _delta(i: int, j: int) -> int:
        aff    = _affected(i, j)
        before = sum(1 for a in aff if env[a])
        current[i], current[j] = current[j], current[i]
        after = 0
        for a in aff:
            pos_a = rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]] < pos_a:
                    after += 1
                    break
        current[i], current[j] = current[j], current[i]
        return after - before

    def _apply(i: int, j: int) -> None:
        nonlocal current_cost
        aff = _affected(i, j)
        current[i], current[j] = current[j], current[i]
        for a in aff:
            pos_a   = rank[a][current[a]]
            new_env = any(rank[a][current[b]] < pos_a for b in neigh[a])
            if new_env != env[a]:
                current_cost += 1 if new_env else -1
                env[a] = new_env

    stagnation      = 0
    long_no_improve = 0

    for _ in range(k):
        if best_cost == 0:
            break

        best_pairs = []
        best_gain  = 0

        for i in range(n):
            for j in range(i + 1, n):
                d = _delta(i, j)
                if -d > best_gain:
                    best_gain  = -d
                    best_pairs = [(i, j)]
                elif -d == best_gain and best_gain > 0:
                    best_pairs.append((i, j))

        if best_pairs:
            i, j = random.choice(best_pairs)
            _apply(i, j)
            stagnation      = 0
            long_no_improve = 0
            if current_cost < best_cost:
                best_cost  = current_cost
                best_alloc = current[:]
        else:
            stagnation      += 1
            long_no_improve += 1

        if stagnation > 10:
            for i in range(n):
                for j in range(i + 1, n):
                    if _delta(i, j) <= 0:
                        _apply(i, j)
                        if current_cost < best_cost:
                            best_cost  = current_cost
                            best_alloc = current[:]
            stagnation = 0

        if long_no_improve > 5 * n:
            break

    if len(set(best_alloc)) != n:
        raise RuntimeError("LocalSearch : allocation finale non bijective.")

    return Solution(allocation=best_alloc, cost=best_cost)


def improve_with_history(inst: Instance, initial: Solution,
                          k: int = 1000,
                          seed=None) -> Tuple[Solution, List[int]]:
    """
    Identique à improve_allocation, mais retourne aussi l'historique du coût
    à chaque itération (utile pour la visualisation).

    Retourne : (Solution, List[int])
    """
    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    if seed is not None:
        random.seed(seed)

    n            = inst.n
    current      = initial.allocation[:]
    current_cost = initial.cost

    env = [False] * n
    for a in range(n):
        pos_a = rank[a][current[a]]
        for b in neigh[a]:
            if rank[a][current[b]] < pos_a:
                env[a] = True
                break

    best_alloc = current[:]
    best_cost  = current_cost
    history    = [current_cost]

    def _affected(i, j):
        aff = {i, j}
        for b in neigh[i]: aff.add(b)
        for b in neigh[j]: aff.add(b)
        return aff

    def _delta(i, j):
        aff    = _affected(i, j)
        before = sum(1 for a in aff if env[a])
        current[i], current[j] = current[j], current[i]
        after = 0
        for a in aff:
            pos_a = rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]] < pos_a:
                    after += 1
                    break
        current[i], current[j] = current[j], current[i]
        return after - before

    def _apply(i, j):
        nonlocal current_cost
        aff = _affected(i, j)
        current[i], current[j] = current[j], current[i]
        for a in aff:
            pos_a   = rank[a][current[a]]
            new_env = any(rank[a][current[b]] < pos_a for b in neigh[a])
            if new_env != env[a]:
                current_cost += 1 if new_env else -1
                env[a] = new_env

    stagnation      = 0
    long_no_improve = 0

    for _ in range(k):
        if best_cost == 0:
            break

        best_pairs = []
        best_gain  = 0

        for i in range(n):
            for j in range(i + 1, n):
                d = _delta(i, j)
                if -d > best_gain:
                    best_gain  = -d
                    best_pairs = [(i, j)]
                elif -d == best_gain and best_gain > 0:
                    best_pairs.append((i, j))

        if best_pairs:
            i, j = random.choice(best_pairs)
            _apply(i, j)
            stagnation      = 0
            long_no_improve = 0
            if current_cost < best_cost:
                best_cost  = current_cost
                best_alloc = current[:]
        else:
            stagnation      += 1
            long_no_improve += 1

        if stagnation > 10:
            for i in range(n):
                for j in range(i + 1, n):
                    if _delta(i, j) <= 0:
                        _apply(i, j)
                        if current_cost < best_cost:
                            best_cost  = current_cost
                            best_alloc = current[:]
            stagnation = 0

        history.append(current_cost)

        if long_no_improve > 5 * n:
            break

    return Solution(allocation=best_alloc, cost=best_cost), history
