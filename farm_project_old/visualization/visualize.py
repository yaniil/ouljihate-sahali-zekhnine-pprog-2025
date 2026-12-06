# visualization/visualize.py
# Phase 3 — Visualisation graphique du graphe de rivalités et des allocations.
# Dépendances : matplotlib, networkx.

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from typing import List, Tuple, Optional

from models import Instance, Solution
from algorithms import build_rank, build_neighbors


# ─────────────────────────────────────────────────────────────────────────────
# Utilitaire : calculer les statuts envieux
# ─────────────────────────────────────────────────────────────────────────────

def _compute_envy(inst: Instance, sol: Solution) -> List[bool]:
    """Retourne env[a] = True si l'agent a est en tension dans sol."""
    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    env   = []
    for a in range(inst.n):
        pos_a   = rank[a][sol.allocation[a]]
        envious = any(rank[a][sol.allocation[b]] < pos_a for b in neigh[a])
        env.append(envious)
    return env


# ─────────────────────────────────────────────────────────────────────────────
# Figure 1 : Graphe de rivalités avec une allocation
# ─────────────────────────────────────────────────────────────────────────────

def draw_conflict_graph(inst: Instance, sol: Solution,
                        title: str = "",
                        save_path: Optional[str] = None) -> None:
    env = _compute_envy(inst, sol)

    G = nx.Graph()
    G.add_nodes_from(range(inst.n))
    edges = set()
    for (a, b) in inst.conflicts:
        if a < b:
            edges.add((a, b))
    G.add_edges_from(edges)

    pos = nx.spring_layout(G, seed=42)

    node_colors = ["#e74c3c" if env[a] else "#2ecc71" for a in range(inst.n)]
    labels      = {a: f"a{a}\nr{sol.allocation[a]}" for a in range(inst.n)}

    fig, ax = plt.subplots(figsize=(7, 5))

    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#aaaaaa", width=1.5)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=900)
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax,
                            font_size=8, font_color="white", font_weight="bold")

    patch_ok  = mpatches.Patch(color="#2ecc71", label="Satisfait")
    patch_env = mpatches.Patch(color="#e74c3c", label="En tension")
    ax.legend(handles=[patch_ok, patch_env], loc="upper right", fontsize=9)

    titre = title if title else f"Graphe de rivalités  (C = {sol.cost})"
    ax.set_title(titre, fontsize=12, fontweight="bold")
    ax.axis("off")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  → Sauvegardé : {save_path}")
    else:
        plt.savefig("conflict_graph.png", dpi=150, bbox_inches="tight")
        print("  → Sauvegardé : conflict_graph.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Figure 2 : Comparaison côte à côte de plusieurs solutions
# ─────────────────────────────────────────────────────────────────────────────

def draw_comparison(inst: Instance,
                    solutions: List[Tuple[str, Solution]],
                    save_path: Optional[str] = None) -> None:
    n_sol = len(solutions)
    fig, axes = plt.subplots(1, n_sol, figsize=(5 * n_sol, 5))

    if n_sol == 1:
        axes = [axes]

    G = nx.Graph()
    G.add_nodes_from(range(inst.n))
    for (a, b) in inst.conflicts:
        if a < b:
            G.add_edge(a, b)

    pos = nx.spring_layout(G, seed=42)

    for ax, (label, sol) in zip(axes, solutions):
        env         = _compute_envy(inst, sol)
        node_colors = ["#e74c3c" if env[a] else "#2ecc71" for a in range(inst.n)]
        labels_map  = {a: f"a{a}\nr{sol.allocation[a]}" for a in range(inst.n)}

        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#aaaaaa", width=1.5)
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=800)
        nx.draw_networkx_labels(G, pos, labels=labels_map, ax=ax,
                                font_size=8, font_color="white", font_weight="bold")

        n_env = sum(env)
        ax.set_title(f"{label}\nC = {sol.cost}  ({n_env} en tension)",
                     fontsize=10, fontweight="bold")
        ax.axis("off")

    patch_ok  = mpatches.Patch(color="#2ecc71", label="Satisfait")
    patch_env = mpatches.Patch(color="#e74c3c", label="En tension")
    fig.legend(handles=[patch_ok, patch_env],
               loc="lower center", ncol=2, fontsize=9, bbox_to_anchor=(0.5, -0.02))

    fig.suptitle("Comparaison des allocations", fontsize=13, fontweight="bold")
    plt.tight_layout()

    path = save_path or "comparison.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    print(f"  → Sauvegardé : {path}")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Figure 3 : Évolution du coût au fil des itérations
# ─────────────────────────────────────────────────────────────────────────────

def plot_cost_evolution(history: List[int],
                        label: str = "LocalSearch",
                        save_path: Optional[str] = None) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(history, color="#2980b9", linewidth=1.8, label=label)
    ax.set_xlabel("Itération", fontsize=11)
    ax.set_ylabel("C(S) — agents en tension", fontsize=11)
    ax.set_title("Évolution du coût au fil des itérations", fontsize=12, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    path = save_path or "cost_evolution.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    print(f"  → Sauvegardé : {path}")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Affichage texte (terminal)
# ─────────────────────────────────────────────────────────────────────────────

def print_solution(inst: Instance, sol: Solution, label: str = "") -> None:
    """Affichage terminal compact d'une solution."""
    rank  = build_rank(inst)
    neigh = build_neighbors(inst)
    env   = _compute_envy(inst, sol)

    titre = f"{label}  (C = {sol.cost})" if label else f"C = {sol.cost}"
    print(f"\n{'─'*55}")
    print(f"  {titre}")
    print(f"{'─'*55}")
    print(f"  {'Agent':<6} {'Ressource':<10} {'Rang':<6} Statut")
    for a in range(inst.n):
        res  = sol.allocation[a]
        rang = rank[a][res] + 1
        stat = "⚡ EN TENSION" if env[a] else "✓ ok"
        print(f"  a{a:<5} r{res:<9} #{rang:<5} {stat}")
    print()
