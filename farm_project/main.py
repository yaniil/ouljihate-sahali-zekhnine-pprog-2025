# main.py — Point d'entrée unique du projet

from core.instance_io import read_instance
from core.models import Instance
from algorithms import (
    greedy_allocation, improve_allocation, improve_with_history,
    build_neighbors, random_serial_dictatorship,
    build_preferred_sets_from_top_t, cost_2025,
    solve_dey2025_algo1, solve_dey2025_algo2,
    improve_allocation_ils,
)
from visualization.visualize import (
    draw_conflict_graph, draw_comparison,
    plot_cost_evolution, print_solution,
)
from tests.test_algorithms import test_instance_file, stress_test

import os

RESULTS_DIR = "Résultats"
os.makedirs(RESULTS_DIR, exist_ok=True)


def compare_algorithms_on_file(
    filename: str,
    k: int = 1000,
    seed: int = 0,
    rsd_trials: int = 300,
    algo2_t: int = 2,
    algo2_max_states: int = 200_000,
) -> None:
    """
    Compare tous les algorithmes sur une instance fichier et
    génère les visualisations.
    """
    inst  = read_instance(filename)
    neigh = build_neighbors(inst)

    print(f"\n=== Instance : {filename}  (n={inst.n}) ===\n")

    # ── Algorithmes C ──────────────────────────────────────────────────────
    g          = greedy_allocation(inst)
    ls, history = improve_with_history(inst, g, k=k, seed=seed)
    rsd        = random_serial_dictatorship(inst, trials=rsd_trials, seed=seed)
    ils        = improve_allocation_ils(inst, g, seed=seed)

    print_solution(inst, g,   label="Greedy")
    print_solution(inst, ls,  label="LocalSearch")
    print_solution(inst, rsd, label="RSD")
    print_solution(inst, ils, label="ILS")

    # ── Visualisations ─────────────────────────────────────────────────────
    print("\n--- Génération des visualisations ---")

    draw_conflict_graph(
        inst, ls,
        title=f"Graphe de rivalités — LocalSearch  (C={ls.cost})",
        save_path=os.path.join(RESULTS_DIR, "graph_local_search.png"))

    draw_comparison(
        inst,
        [("Greedy", g), ("LocalSearch", ls), ("RSD", rsd)],
        save_path=os.path.join(RESULTS_DIR, "comparison.png"))

    plot_cost_evolution(
        history, label="LocalSearch",
        save_path=os.path.join(RESULTS_DIR, "cost_evolution.png"))

    # ── Coût C2025 ─────────────────────────────────────────────────────────
    P1 = build_preferred_sets_from_top_t(inst, t=1)
    print("\n--- Coût C2025 (t=1) ---")
    for lbl, sol in [("Greedy", g), ("LocalSearch", ls),
                     ("RSD", rsd), ("ILS", ils)]:
        print(f"  {lbl:<14} C2025 = {cost_2025(sol.allocation, inst, P1, neigh)}")

    # ── Dey 2025 Algo 1 ────────────────────────────────────────────────────
    print("\n--- Dey 2025 Algo 1 (exact, t=1) ---")
    a1  = solve_dey2025_algo1(inst, optimally_happy=False)
    a1h = solve_dey2025_algo1(inst, optimally_happy=True)
    print(f"  Algo1          C2025 = {a1.cost}   alloc = {a1.allocation}")
    print(f"  Algo1 + Happy  C2025 = {a1h.cost}  alloc = {a1h.allocation}")

    # ── Dey 2025 Algo 2 ────────────────────────────────────────────────────
    print(f"\n--- Dey 2025 Algo 2 (exact, t={algo2_t}) ---")
    try:
        a2  = solve_dey2025_algo2(inst, t=algo2_t, optimally_happy=False,
                                   max_states=algo2_max_states)
        a2h = solve_dey2025_algo2(inst, t=algo2_t, optimally_happy=True,
                                   max_states=algo2_max_states)
        P2 = build_preferred_sets_from_top_t(inst, t=algo2_t)
        print(f"  Algo2          C2025 = {a2.cost}   alloc = {a2.allocation}")
        print(f"  Algo2 + Happy  C2025 = {a2h.cost}  alloc = {a2h.allocation}")
    except RuntimeError as e:
        print(f"  Algo2 : {e}")


if __name__ == "__main__":
    print("=== Ferme intelligente — Minimisation de l'envy ===\n")
    print("  1 — Tester un fichier (Greedy + LocalSearch)")
    print("  2 — Stress test aléatoire")
    print("  3 — Comparaison complète (tous algos + visualisations)")

    choix = input("\nVotre choix (1/2/3) : ").strip()

    if choix == "1":
        filename = input("Fichier : ").strip()
        test_instance_file(filename, k=1000, seed=0)

    elif choix == "2":
        stress_test(trials=200, n_min=4, n_max=12,
                    conflict_prob=0.25, k=500, seed=0, verbose=5)

    elif choix == "3":
        filename = input("Fichier : ").strip()
        compare_algorithms_on_file(filename, k=1000, seed=0,
                                    rsd_trials=300, algo2_t=2)
    else:
        print("Choix invalide.")
