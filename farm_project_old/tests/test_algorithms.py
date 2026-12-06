# tests/test_algorithms.py

import os
import random
from typing import Optional, Set, Tuple, List

from core.models import Instance
from core.instance_io import read_instance, write_instance
from algorithms import greedy_allocation, improve_allocation


def test_instance_file(filename: str, k: int = 1000, seed=None) -> None:
    """Vérifie les invariants de base sur une instance fichier."""
    inst = read_instance(filename)

    g    = greedy_allocation(inst)
    best = improve_allocation(inst, g, k=k, seed=seed)

    assert len(set(best.allocation)) == inst.n,      "Allocation non injective"
    assert sorted(best.allocation) == list(range(inst.n)), "Allocation non bijective"
    assert 0 <= best.cost <= inst.n,                 "Coût hors bornes"
    assert best.cost <= g.cost,                      "LocalSearch a dégradé le coût"

    print(f"Instance : {filename}")
    print(f" Glouton  : {g.allocation}  coût = {g.cost}")
    print(f" Amélioré : {best.allocation}  coût = {best.cost}\n")


def random_instance(n: int, conflict_prob: float = 0.25,
                    seed: Optional[int] = None,
                    save_to: Optional[str] = None) -> Instance:
    """Génère une instance aléatoire valide."""
    if seed is not None:
        random.seed(seed)

    preferences: List[List[int]] = []
    for _ in range(n):
        prefs = list(range(n))
        random.shuffle(prefs)
        preferences.append(prefs)

    conflicts: Set[Tuple[int, int]] = set()
    for a in range(n):
        for b in range(n):
            if a != b and random.random() < conflict_prob:
                conflicts.add((a, b))

    inst = Instance(n=n, preferences=preferences, conflicts=conflicts)
    inst.validate()

    if save_to is not None:
        write_instance(inst, save_to)
        print(f"Instance sauvegardée : {save_to}")

    return inst


def stress_test(trials: int = 200, n_min: int = 4, n_max: int = 12,
                conflict_prob: float = 0.25, k: int = 500, seed: int = 0,
                verbose: int = 5, save_dir: Optional[str] = None) -> None:
    """Lance trials instances aléatoires et vérifie les invariants."""
    if save_dir is not None:
        os.makedirs(save_dir, exist_ok=True)

    random.seed(seed)
    for t in range(trials):
        n = random.randint(n_min, n_max)

        save_to = None
        if save_dir is not None:
            save_to = os.path.join(save_dir, f"instance_{t:04d}_n{n}.txt")

        inst = random_instance(n, conflict_prob=conflict_prob,
                               seed=seed + t, save_to=save_to)

        g    = greedy_allocation(inst)
        best = improve_allocation(inst, g, k=k, seed=seed + t)

        assert len(set(best.allocation)) == inst.n
        assert sorted(best.allocation) == list(range(inst.n))
        assert 0 <= best.cost <= inst.n
        assert best.cost <= g.cost

        if t < verbose:
            print(f"Test {t+1}: n={n}, coût glouton={g.cost}, "
                  f"coût amélioré={best.cost}")

    print(f"Stress test OK ({trials} instances aléatoires)")
