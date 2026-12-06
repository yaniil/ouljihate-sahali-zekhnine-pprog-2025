# benchmark_ils.py — Comparaison ILS séquentiel vs ILS parallèle
"""
Lance un ensemble d'instances aléatoires et compare :
  - ILS normal    (workers=1, séquentiel)
  - ILS parallèle (workers=None, tous les cœurs)

Affiche à la fin le temps d'exécution moyen et le coût moyen pour chacun.

Lancer depuis la racine du projet :
    python benchmark_ils.py
"""

import random
import time
import statistics
from multiprocessing import cpu_count

from core.models import Instance
from algorithms import greedy_allocation, improve_allocation_ils

# ══════════════════════════════════════════════════════════════════════════════
# Paramètres du benchmark — modifiables
# ══════════════════════════════════════════════════════════════════════════════

N_INSTANCES   = 5      # nombre d'instances testées
N             = 30      # taille de chaque instance (nombre d'animaux)
CONFLICT_PROB = 0.5      # densité du graphe de conflits
ILS_RESTARTS  = 10       # nombre de restarts ILS
ILS_LS_ITER   = 150      # itérations max par passe LocalSearch
MASTER_SEED   = 42       # reproductibilité

# ══════════════════════════════════════════════════════════════════════════════
# Générateur d'instances
# ══════════════════════════════════════════════════════════════════════════════

def random_instance(n: int, conflict_prob: float, seed: int) -> Instance:
    rng         = random.Random(seed)
    preferences = [list(range(n)) for _ in range(n)]
    for p in preferences:
        rng.shuffle(p)
    conflicts = set()
    for a in range(n):
        for b in range(n):
            if a != b and rng.random() < conflict_prob:
                conflicts.add((a, b))
                conflicts.add((b, a))
    return Instance(n=n, preferences=preferences, conflicts=conflicts)

# ══════════════════════════════════════════════════════════════════════════════
# Benchmark
# ══════════════════════════════════════════════════════════════════════════════

def run_benchmark():
    workers = cpu_count()

    print("=" * 60)
    print("  Benchmark ILS séquentiel vs ILS parallèle")
    print("=" * 60)
    print(f"  Instances      : {N_INSTANCES}")
    print(f"  n              : {N}")
    print(f"  Densité        : {CONFLICT_PROB}")
    print(f"  ILS restarts   : {ILS_RESTARTS}")
    print(f"  LS iter/passe  : {ILS_LS_ITER}")
    print(f"  Cœurs dispo    : {workers}")
    print("=" * 60)
    print()

    seq_times  = []
    seq_costs  = []
    par_times  = []
    par_costs  = []

    for i in range(N_INSTANCES):
        seed = MASTER_SEED + i * 1000
        inst = random_instance(N, CONFLICT_PROB, seed)
        init = greedy_allocation(inst)

        # ── ILS séquentiel ────────────────────────────────────────────────────
        t0       = time.perf_counter()
        sol_seq  = improve_allocation_ils(inst, init,
                                          restarts=ILS_RESTARTS,
                                          ls_iter=ILS_LS_ITER,
                                          seed=seed,
                                          workers=1)
        t_seq    = time.perf_counter() - t0
        seq_times.append(t_seq)
        seq_costs.append(sol_seq.cost)

        # ── ILS parallèle ─────────────────────────────────────────────────────
        t0       = time.perf_counter()
        sol_par  = improve_allocation_ils(inst, init,
                                          restarts=ILS_RESTARTS,
                                          ls_iter=ILS_LS_ITER,
                                          seed=seed,
                                          workers=None)
        t_par    = time.perf_counter() - t0
        par_times.append(t_par)
        par_costs.append(sol_par.cost)

        print(f"  [{i+1:2d}/{N_INSTANCES}]  "
              f"séq : {t_seq:6.2f}s  coût={sol_seq.cost:3d}  |  "
              f"par : {t_par:6.2f}s  coût={sol_par.cost:3d}  "
              f"(speedup ×{t_seq/t_par:.1f})")

    # ── Résumé ────────────────────────────────────────────────────────────────
    print()
    print("=" * 60)
    print("  RÉSULTATS")
    print("=" * 60)
    print()
    print(f"  {'':25s}  {'Séquentiel':>12}  {'Parallèle':>12}")
    print(f"  {'-'*52}")
    print(f"  {'Temps moyen (s)':25s}  "
          f"{statistics.mean(seq_times):>12.2f}  "
          f"{statistics.mean(par_times):>12.2f}")
    print(f"  {'Temps médian (s)':25s}  "
          f"{statistics.median(seq_times):>12.2f}  "
          f"{statistics.median(par_times):>12.2f}")
    print(f"  {'Temps total (s)':25s}  "
          f"{sum(seq_times):>12.2f}  "
          f"{sum(par_times):>12.2f}")
    print(f"  {'Coût moyen':25s}  "
          f"{statistics.mean(seq_costs):>12.2f}  "
          f"{statistics.mean(par_costs):>12.2f}")
    print(f"  {'Coût médian':25s}  "
          f"{statistics.median(seq_costs):>12.2f}  "
          f"{statistics.median(par_costs):>12.2f}")
    print(f"  {'Meilleur coût':25s}  "
          f"{min(seq_costs):>12}  "
          f"{min(par_costs):>12}")
    print(f"  {'Pire coût':25s}  "
          f"{max(seq_costs):>12}  "
          f"{max(par_costs):>12}")
    print()

    speedup = statistics.mean(seq_times) / statistics.mean(par_times)
    print(f"  Speedup moyen   : ×{speedup:.2f}  "
          f"(théorique max ×{workers} sur {workers} cœurs)")
    print(f"  Efficacité      : {speedup / workers * 100:.0f}%")
    print()
    print("=" * 60)


if __name__ == "__main__":
    run_benchmark()
