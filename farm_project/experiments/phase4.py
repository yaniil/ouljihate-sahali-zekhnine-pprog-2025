# experiments/phase4.py — Analyse expérimentale Phase 4
"""
Algorithmes comparés : SD (Greedy), RSD, LocalSearch, ILS
Lancer depuis la racine du projet :  python -m experiments.phase4
"""

import random
import time
import csv
import statistics
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from core.models import Instance, Solution
from core.instance_io import write_instance
from algorithms import (
    greedy_allocation, serial_dictatorship, random_serial_dictatorship,
    improve_allocation, improve_allocation_ils,
    build_rank, build_neighbors, cost,
)

# ══════════════════════════════════════════════════════════════════════════
# Paramètres
# ══════════════════════════════════════════════════════════════════════════
N_VALUES       = [100]
DENSITY_VALUES = [0.8]
N_INSTANCES    = 3
RSD_TRIALS     = 50
LS_K           = 200
ILS_RESTARTS   = 10
MASTER_SEED    = 42

OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "..", "Résultats")
INSTANCES_DIR = os.path.join(OUTPUT_DIR, "instances")
os.makedirs(OUTPUT_DIR,    exist_ok=True)
os.makedirs(INSTANCES_DIR, exist_ok=True)

ALGOS = ["SD", "RSD", "LocalSearch", "ILS"]

COLORS = {
    "SD":          "#378ADD",
    "RSD":         "#1D9E75",
    "LocalSearch": "#D85A30",
    "ILS":         "#8E44AD",
}
MARKERS = {
    "SD":          "o",
    "RSD":         "s",
    "LocalSearch": "^",
    "ILS":         "D",
}
LABELS = {
    "SD":          "Greedy (SD)",
    "RSD":         "RSD",
    "LocalSearch": "LocalSearch",
    "ILS":         "ILS (amélioré)",
}

# ══════════════════════════════════════════════════════════════════════════
# Générateur d'instances
# ══════════════════════════════════════════════════════════════════════════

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

# ══════════════════════════════════════════════════════════════════════════
# Exécution des algorithmes
# ══════════════════════════════════════════════════════════════════════════

def run_all(inst: Instance, seed: int):
    results = {}

    t0 = time.perf_counter()
    sol_sd = serial_dictatorship(inst, list(range(inst.n)))
    results["SD"] = (sol_sd.cost, (time.perf_counter() - t0) * 1000)

    t0 = time.perf_counter()
    sol_rsd = random_serial_dictatorship(inst, trials=RSD_TRIALS, seed=seed)
    results["RSD"] = (sol_rsd.cost, (time.perf_counter() - t0) * 1000)

    t0 = time.perf_counter()
    sol_ls = improve_allocation(inst, sol_sd, k=LS_K, seed=seed)
    results["LocalSearch"] = (sol_ls.cost, (time.perf_counter() - t0) * 1000)

    t0 = time.perf_counter()
    sol_ils = improve_allocation_ils(inst, sol_sd,
                                      restarts=ILS_RESTARTS, seed=seed,
                                      workers=None)
    results["ILS"] = (sol_ils.cost, (time.perf_counter() - t0) * 1000)

    return results

# ══════════════════════════════════════════════════════════════════════════
# Collecte des données
# ══════════════════════════════════════════════════════════════════════════

def collect():
    rows  = []
    total = len(N_VALUES) * len(DENSITY_VALUES)
    done  = 0

    for density in DENSITY_VALUES:
        for n in N_VALUES:
            done += 1
            print(f"[{done:3d}/{total}]  n={n:3d}  densité={density:.1f} ...",
                  end=" ", flush=True)

            costs = {a: [] for a in ALGOS}
            times = {a: [] for a in ALGOS}

            for i in range(N_INSTANCES):
                seed = MASTER_SEED + i * 1000 + n * 100 + int(density * 10)
                inst = random_instance(n, density, seed)
                fname = os.path.join(INSTANCES_DIR,
                                     f"inst_n{n}_d{int(density*10):02d}_i{i:03d}.txt")
                write_instance(inst, fname)
                res = run_all(inst, seed)
                for a in ALGOS:
                    c_val, t_val = res[a]
                    costs[a].append(c_val)
                    times[a].append(t_val)

            row = {"n": n, "density": density}
            for a in ALGOS:
                row[f"{a}_mean"]    = round(statistics.mean(costs[a]), 3)
                row[f"{a}_std"]     = round(
                    statistics.stdev(costs[a]) if len(costs[a]) > 1 else 0, 3)
                row[f"{a}_worst"]   = max(costs[a])
                row[f"{a}_time_ms"] = round(statistics.mean(times[a]), 3)
                row[f"{a}_gain_pct"] = round(
                    (1 - row[f"{a}_mean"] / row["SD_mean"]) * 100
                    if row["SD_mean"] > 0 else 0, 1)
            rows.append(row)
            print(f"SD={row['SD_mean']:.1f}  RSD={row['RSD_mean']:.1f}"
                  f"  LS={row['LocalSearch_mean']:.1f}"
                  f"  ILS={row['ILS_mean']:.1f}")

    return rows

# ══════════════════════════════════════════════════════════════════════════
# Export CSV
# ══════════════════════════════════════════════════════════════════════════

def save_csv(rows):
    path = os.path.join(OUTPUT_DIR, "phase4_results.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nCSV sauvegardé : {path}")

# ══════════════════════════════════════════════════════════════════════════
# Graphiques
# ══════════════════════════════════════════════════════════════════════════

STYLE = dict(linewidth=1.8, markersize=5)

def _fig():
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return fig, ax

def _save(fig, name):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Graphique sauvegardé : {path}")

def plot_mean_by_n(rows):
    fig, ax = _fig()
    d    = 0.3
    data = [r for r in rows if r["density"] == d]
    ns   = [r["n"] for r in data]
    for a in ALGOS:
        ax.plot(ns, [r[f"{a}_mean"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.set_xlabel("Taille n")
    ax.set_ylabel("C(S) moyen")
    ax.set_title(f"C(S) moyen selon n  (densité={d}, {N_INSTANCES} instances)")
    ax.legend()
    _save(fig, "phase4_mean.png")

def plot_mean_by_density(rows):
    fig, ax = _fig()
    n    = 20
    data = [r for r in rows if r["n"] == n]
    ds   = [r["density"] for r in data]
    for a in ALGOS:
        ax.plot(ds, [r[f"{a}_mean"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.set_xlabel("Densité du graphe de rivalités")
    ax.set_ylabel("C(S) moyen")
    ax.set_title(f"Impact de la densité  (n={n}, {N_INSTANCES} instances)")
    ax.legend()
    _save(fig, "phase4_density.png")

def plot_variance_by_n(rows):
    fig, ax = _fig()
    d    = 0.3
    data = [r for r in rows if r["density"] == d]
    ns   = [r["n"] for r in data]
    for a in ALGOS:
        ax.plot(ns, [r[f"{a}_std"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.set_xlabel("Taille n")
    ax.set_ylabel("Écart-type de C(S)")
    ax.set_title(f"Variance de C(S) selon n  (densité={d})")
    ax.legend()
    _save(fig, "phase4_variance.png")

def plot_worstcase_by_n(rows):
    fig, ax = _fig()
    d    = 0.3
    data = [r for r in rows if r["density"] == d]
    ns   = [r["n"] for r in data]
    for a in ALGOS:
        ax.plot(ns, [r[f"{a}_worst"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.set_xlabel("Taille n")
    ax.set_ylabel("Pire cas C(S)")
    ax.set_title(f"Pire cas de C(S) selon n  (densité={d})")
    ax.legend()
    _save(fig, "phase4_worstcase.png")

def plot_time_by_n(rows):
    fig, ax = _fig()
    d    = 0.3
    data = [r for r in rows if r["density"] == d]
    ns   = [r["n"] for r in data]
    for a in ALGOS:
        ax.plot(ns, [r[f"{a}_time_ms"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.set_xlabel("Taille n")
    ax.set_ylabel("Temps moyen (ms)")
    ax.set_title(f"Temps d'exécution selon n  (densité={d})")
    ax.legend()
    _save(fig, "phase4_time.png")

def plot_gain_by_n(rows):
    fig, ax = _fig()
    d    = 0.3
    data = [r for r in rows if r["density"] == d]
    ns   = [r["n"] for r in data]
    for a in ["RSD", "LocalSearch", "ILS"]:
        ax.plot(ns, [r[f"{a}_gain_pct"] for r in data],
                label=LABELS[a], color=COLORS[a], marker=MARKERS[a], **STYLE)
    ax.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    ax.set_xlabel("Taille n")
    ax.set_ylabel("Réduction de C(S) vs SD (%)")
    ax.set_title(f"Gain relatif par rapport à Greedy (SD)  (densité={d})")
    ax.yaxis.set_major_formatter(ticker.PercentFormatter())
    ax.legend()
    _save(fig, "phase4_gain.png")

def plot_heatmap(rows):
    ns   = sorted(set(r["n"] for r in rows))
    ds   = sorted(set(r["density"] for r in rows))
    data = [[next(r["ILS_mean"] for r in rows
                  if r["n"] == n and r["density"] == d)
             for n in ns] for d in ds]

    fig, ax = plt.subplots(figsize=(8, 4))
    im = ax.imshow(data, aspect="auto", cmap="YlOrRd",
                   origin="lower", interpolation="nearest")
    ax.set_xticks(range(len(ns))); ax.set_xticklabels(ns)
    ax.set_yticks(range(len(ds))); ax.set_yticklabels(ds)
    ax.set_xlabel("Taille n")
    ax.set_ylabel("Densité")
    ax.set_title("C(S) moyen — ILS (amélioré)")
    plt.colorbar(im, ax=ax, label="C(S) moyen")
    fig.tight_layout()
    _save(fig, "phase4_heatmap.png")

def print_summary(rows):
    print("\n" + "=" * 70)
    print("RÉSUMÉ — densité=0.3")
    print("=" * 70)
    print(f"{'n':>5}  {'SD':>6}  {'RSD':>6}  {'LS':>6}  {'ILS':>6}"
          f"  {'Gain LS':>8}  {'Gain ILS':>9}")
    print("-" * 70)
    for r in rows:
        if r["density"] == 0.3:
            print(f"{r['n']:>5}  {r['SD_mean']:>6.2f}  {r['RSD_mean']:>6.2f}"
                  f"  {r['LocalSearch_mean']:>6.2f}  {r['ILS_mean']:>6.2f}"
                  f"  {r['LocalSearch_gain_pct']:>7.1f}%"
                  f"  {r['ILS_gain_pct']:>8.1f}%")

# ══════════════════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("Phase 4 — Analyse expérimentale")
    print(f"Algorithmes  : {ALGOS}")
    print(f"Configurations : n={N_VALUES}, densité={DENSITY_VALUES}")
    print(f"Instances/config : {N_INSTANCES}  |  RSD trials : {RSD_TRIALS}"
          f"  |  LS k : {LS_K}  |  ILS restarts : {ILS_RESTARTS}")
    print()

    rows = collect()
    save_csv(rows)

    print("\nGénération des graphiques...")
    plot_mean_by_n(rows)
    plot_mean_by_density(rows)
    plot_variance_by_n(rows)
    plot_worstcase_by_n(rows)
    plot_time_by_n(rows)
    plot_gain_by_n(rows)
    plot_heatmap(rows)

    print_summary(rows)
    print(f"\nPhase 4 terminée. Fichiers dans {OUTPUT_DIR}/")
