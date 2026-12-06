# main.py

from tests import test_instance_file, stress_test
from instance_io import read_instance
from algorithms import (greedy_allocation, improve_allocation, improve_with_history,
                        build_neighbors, random_serial_dictatorship,
                        build_preferred_sets_from_top_t, cost_2025,
                        solve_dey2025_algo1, solve_dey2025_algo2)
from visualization.visualize import (draw_conflict_graph, draw_comparison,
                                     plot_cost_evolution, print_solution)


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
    génère les visualisations de la Phase 3.
    """
    inst  = read_instance(filename)
    neigh = build_neighbors(inst)

    print(f"\n=== Instance : {filename}  (n={inst.n}) ===\n")

    # ── Algorithmes optimisant C ───────────────────────────────────────────
    g          = greedy_allocation(inst)
    ls, history = improve_with_history(inst, g, k=k, seed=seed)
    rsd        = random_serial_dictatorship(inst, trials=rsd_trials, seed=seed)

    # Affichage terminal
    print_solution(inst, g,   label="Greedy")
    print_solution(inst, ls,  label="LocalSearch")
    print_solution(inst, rsd, label="RSD")

    # ── Visualisations Phase 3 ─────────────────────────────────────────────
    print("\n--- Génération des visualisations ---")

    # Figure 1 : graphe de rivalités avec la meilleure solution (LS)
    draw_conflict_graph(inst, ls,
                        title=f"Graphe de rivalités — LocalSearch  (C={ls.cost})",
                        save_path="Résultats/graph_local_search.png")

    # Figure 2 : comparaison côte à côte des trois algorithmes
    draw_comparison(inst,
                    [("Greedy", g), ("LocalSearch", ls), ("RSD", rsd)],
                    save_path="Résultats/comparison.png")

    # Figure 3 : évolution du coût au fil des itérations
    plot_cost_evolution(history,
                        label="LocalSearch",
                        save_path="Résultats/cost_evolution.png")

    # ── Coût C2025 (t=1) ──────────────────────────────────────────────────
    P1 = build_preferred_sets_from_top_t(inst, t=1)
    print("\n--- Coût C2025 (t=1) sur les allocations ---")
    for lbl, sol in [("Greedy", g), ("LocalSearch", ls), ("RSD", rsd)]:
        print(f"  {lbl:<14} C2025 = {cost_2025(sol.allocation, inst, P1, neigh)}")

    # ── Dey 2025 Algorithm 1 ──────────────────────────────────────────────
    print("\n--- Dey 2025 Algo 1 (exact, t=1) ---")
    a1  = solve_dey2025_algo1(inst, optimally_happy=False)
    a1h = solve_dey2025_algo1(inst, optimally_happy=True)
    print(f"  Algo1          C2025 = {a1.cost}   alloc = {a1.allocation}")
    print(f"  Algo1 + Happy  C2025 = {a1h.cost}  alloc = {a1h.allocation}")

    # ── Dey 2025 Algorithm 2 ──────────────────────────────────────────────
    print(f"\n--- Dey 2025 Algo 2 (exact, t={algo2_t}, max_states={algo2_max_states}) ---")
    try:
        a2  = solve_dey2025_algo2(inst, t=algo2_t, optimally_happy=False,
                                   max_states=algo2_max_states)
        a2h = solve_dey2025_algo2(inst, t=algo2_t, optimally_happy=True,
                                   max_states=algo2_max_states)
        P2 = build_preferred_sets_from_top_t(inst, t=algo2_t)
        print(f"  Algo2          C2025 = {a2.cost}   alloc = {a2.allocation}")
        print(f"  Algo2 + Happy  C2025 = {a2h.cost}  alloc = {a2h.allocation}")
        print(f"  (check) C2025 Algo2       = {cost_2025(a2.allocation,  inst, P2, neigh)}")
        print(f"  (check) C2025 Algo2+Happy = {cost_2025(a2h.allocation, inst, P2, neigh)}")
    except RuntimeError as e:
        print(f"  Algo2 : {e}")


if __name__ == "__main__":
    print("Mode d'exécution :")
    print("  1 - Tester un fichier (Greedy + LocalSearch)")
    print("  2 - Stress test aléatoire")
    print("  3 - Les deux")
    print("  4 - Comparaison complète (tous algos + visualisations)")

    choix = input("Votre choix (1/2/3/4) : ").strip()

    if choix == "1":
        filename = input("Fichier : ").strip()
        test_instance_file(filename, k=1000, seed=0)

    elif choix == "2":
        stress_test(trials=200, n_min=4, n_max=12,
                    conflict_prob=0.25, k=500, seed=0, verbose=5)

    elif choix == "3":
        filename = input("Fichier : ").strip()
        test_instance_file(filename, k=1000, seed=0)
        print("\n--- Stress test ---\n")
        stress_test(trials=200, n_min=4, n_max=12,
                    conflict_prob=0.25, k=500, seed=0, verbose=5)

    elif choix == "4":
        filename = input("Fichier : ").strip()
        compare_algorithms_on_file(
            filename,
            k=1000,
            seed=0,
            rsd_trials=300,
            algo2_t=2,
            algo2_max_states=200_000,
        )

    else:
        print("Choix invalide.")