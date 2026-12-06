"""
demo_gui.py — Interface graphique animée — SCRIPT AUTONOME
Montre l'algorithme LocalSearch en action en temps réel sur le graphe de rivalités.

Usage :  python demo_gui.py [fichier_instance]
Défaut : instance_4.txt
Sortie : demo_animation.gif  +  demo_final.png  (dans le même dossier)
"""

import sys, os, random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation, PillowWriter
import networkx as nx

# ─── Couleurs ────────────────────────────────────────────────────────────────
BG      = "#0F1923"
PANEL   = "#16253A"
GREEN   = "#2ECC71"
RED     = "#E74C3C"
TEAL    = "#2A9D8F"
GOLD    = "#E9C46A"
WHITE   = "#ECF0F1"
MID     = "#7F8C8D"
EDGE_C  = "#3D5A80"
COL_SD  = "#378ADD"
COL_RSD = "#1D9E75"
COL_LS  = "#D85A30"

# ─── Lecture de l instance ───────────────────────────────────────────────────
def read_instance(path):
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    idx = 0
    n, m = map(int, lines[idx].split()); idx += 1
    prefs = []
    for _ in range(n):
        prefs.append(list(map(int, lines[idx].split()))); idx += 1
    k = int(lines[idx]); idx += 1
    conflicts = set()
    for _ in range(k):
        a, b = map(int, lines[idx].split()); idx += 1
        conflicts.add((a, b)); conflicts.add((b, a))
    return n, prefs, conflicts

# ─── Utilitaires ─────────────────────────────────────────────────────────────
def build_rank(prefs, n):
    rank = [[0]*n for _ in range(n)]
    for a in range(n):
        for pos, res in enumerate(prefs[a]):
            rank[a][res] = pos
    return rank

def build_neigh(conflicts, n):
    neigh = [[] for _ in range(n)]
    for (a, b) in conflicts:
        neigh[a].append(b)
    return neigh

def compute_cost(alloc, rank, neigh, n):
    c = 0
    for a in range(n):
        pos_a = rank[a][alloc[a]]
        for b in neigh[a]:
            if rank[a][alloc[b]] < pos_a:
                c += 1; break
    return c

def compute_envy(alloc, rank, neigh, n):
    env = []
    for a in range(n):
        pos_a = rank[a][alloc[a]]
        envious = any(rank[a][alloc[b]] < pos_a for b in neigh[a])
        env.append(envious)
    return env

# ─── Algorithmes ─────────────────────────────────────────────────────────────
def greedy(prefs, n):
    alloc = [-1]*n; used = set()
    for a in range(n):
        for res in prefs[a]:
            if res not in used:
                alloc[a] = res; used.add(res); break
    return alloc

def serial_dictatorship(prefs, n, order):
    alloc = [-1]*n; avail = set(range(n))
    for a in order:
        for res in prefs[a]:
            if res in avail:
                alloc[a] = res; avail.remove(res); break
    return alloc

def rsd(prefs, n, rank, neigh, trials=200, seed=0):
    random.seed(seed)
    base = list(range(n))
    best_alloc = None; best_c = n + 1
    for _ in range(trials):
        random.shuffle(base)
        alloc = serial_dictatorship(prefs, n, base)
        c = compute_cost(alloc, rank, neigh, n)
        if c < best_c:
            best_c = c; best_alloc = alloc[:]
        if best_c == 0: break
    return best_alloc, best_c

def local_search_frames(prefs, n, rank, neigh, initial_alloc, seed=42):
    random.seed(seed)
    current = initial_alloc[:]
    current_cost = compute_cost(current, rank, neigh, n)
    env = list(compute_envy(current, rank, neigh, n))
    frames = [(current[:], current_cost)]
    best_cost = current_cost

    # Adapte le nombre d'iterations et la strategie selon la taille
    if n <= 20:
        k = 400; sample = None          # exhaustif
    elif n <= 50:
        k = 150; sample = min(300, n*n//4)   # echantillonnage partiel
    else:
        k = 80;  sample = min(200, n*n//8)   # echantillonnage agressif

    all_pairs = [(i,j) for i in range(n) for j in range(i+1,n)]

    def affected(i, j):
        aff = {i, j}
        for b in neigh[i]: aff.add(b)
        for b in neigh[j]: aff.add(b)
        return aff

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

    stagnation = 0; long_stag = 0
    for it in range(k):
        if best_cost == 0: break
        pairs = random.sample(all_pairs, sample) if sample else all_pairs
        best_pairs = []; best_gain = 0
        for (i, j) in pairs:
            d = delta(i, j)
            if -d > best_gain:
                best_gain = -d; best_pairs = [(i, j)]
            elif -d == best_gain and best_gain > 0:
                best_pairs.append((i, j))
        if best_pairs:
            i, j = random.choice(best_pairs)
            apply_swap(i, j)
            stagnation = 0; long_stag = 0
            if current_cost < best_cost:
                best_cost = current_cost
        else:
            stagnation += 1; long_stag += 1
        if stagnation > 8:
            sample_div = random.sample(all_pairs, min(len(all_pairs), 150))
            for (i, j) in sample_div:
                if delta(i, j) <= 0:
                    apply_swap(i, j)
                    if current_cost < best_cost:
                        best_cost = current_cost
            stagnation = 0
        frames.append((current[:], current_cost))
        if long_stag > 3*n: break
        if it % 10 == 0:
            print(f"  iter {it}/{k}  C={current_cost}", flush=True)
    return frames


# ─── ILS inline ──────────────────────────────────────────────────────────────
def _ils_local_search(current, env, current_cost, rank, neigh, n, max_iter=150):
    best_cost = current_cost; best_alloc = current[:]
    def aff(i,j):
        s={i,j}
        for b in neigh[i]: s.add(b)
        for b in neigh[j]: s.add(b)
        return s
    def delta(i,j):
        s=aff(i,j); bf=sum(1 for a in s if env[a])
        current[i],current[j]=current[j],current[i]
        af=0
        for a in s:
            p=rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]]<p: af+=1; break
        current[i],current[j]=current[j],current[i]
        return af-bf
    def apply(i,j):
        nonlocal current_cost
        s=aff(i,j); current[i],current[j]=current[j],current[i]
        for a in s:
            p=rank[a][current[a]]; ne=any(rank[a][current[b]]<p for b in neigh[a])
            if ne!=env[a]: current_cost+=1 if ne else -1; env[a]=ne
    stag=0; lng=0
    for _ in range(max_iter):
        if best_cost==0: break
        bp=[]; bg=0
        for i in range(n):
            for j in range(i+1,n):
                d=delta(i,j)
                if -d>bg: bg=-d; bp=[(i,j)]
                elif -d==bg and bg>0: bp.append((i,j))
        if bp:
            i,j=random.choice(bp); apply(i,j); stag=0; lng=0
            if current_cost<best_cost: best_cost=current_cost; best_alloc=current[:]
        else: stag+=1; lng+=1
        if stag>8:
            for i in range(n):
                for j in range(i+1,n):
                    if delta(i,j)<=0: apply(i,j); best_cost=min(best_cost,current_cost)
            stag=0
        if lng>4*n: break
    return best_alloc, best_cost

def run_ils(prefs, n, rank, neigh, g_alloc, restarts=8, seed=42):
    random.seed(seed)
    kick_k = max(2, n//5)
    current=g_alloc[:]
    env=[False]*n
    for a in range(n):
        p=rank[a][current[a]]; env[a]=any(rank[a][current[b]]<p for b in neigh[a])
    cc=compute_cost(current,rank,neigh,n)
    best_alloc,best_cost=_ils_local_search(current,env,cc,rank,neigh,n)
    for r in range(restarts):
        if best_cost==0: break
        kicked=best_alloc[:]
        pairs=random.sample([(i,j) for i in range(n) for j in range(i+1,n)],
                            min(kick_k, n*(n-1)//2))
        for(i,j) in pairs[:kick_k]: kicked[i],kicked[j]=kicked[j],kicked[i]
        env2=[False]*n
        for a in range(n):
            p=rank[a][kicked[a]]; env2[a]=any(rank[a][kicked[b]]<p for b in neigh[a])
        kc=compute_cost(kicked,rank,neigh,n)
        na,nc=_ils_local_search(kicked,env2,kc,rank,neigh,n)
        if nc<best_cost: best_cost=nc; best_alloc=na[:]
    return best_alloc, best_cost

# ─── Chargement ──────────────────────────────────────────────────────────────
INSTANCE_FILE = sys.argv[1] if len(sys.argv) > 1 else "instance_4.txt"
here = os.path.dirname(os.path.abspath(__file__))
path = INSTANCE_FILE if os.path.exists(INSTANCE_FILE) else os.path.join(here, INSTANCE_FILE)

print(f"Chargement : {path}")
n, prefs, conflicts = read_instance(path)
rank  = build_rank(prefs, n)
neigh = build_neigh(conflicts, n)

print("Execution des algorithmes...")
g_alloc  = greedy(prefs, n)
g_cost   = compute_cost(g_alloc, rank, neigh, n)
rsd_alloc, rsd_cost = rsd(prefs, n, rank, neigh, trials=200, seed=0)
frames   = local_search_frames(prefs, n, rank, neigh, g_alloc, seed=42)
ls_cost  = min(f[1] for f in frames)

ils_alloc, ils_cost = run_ils(prefs, n, rank, neigh, g_alloc, restarts=8, seed=42)
print(f"  Greedy : C = {g_cost}")
print(f"  RSD    : C = {rsd_cost}")
print(f"  LS     : C = {ls_cost}  ({len(frames)} frames)")
print(f"  ILS    : C = {ils_cost}")

# ─── NetworkX layout ─────────────────────────────────────────────────────────
G = nx.Graph()
G.add_nodes_from(range(n))
for (a, b) in conflicts:
    if a < b: G.add_edge(a, b)
pos = nx.spring_layout(G, seed=42, k=1.8)

# ─── Figure ──────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 8), facecolor=BG)
fig.patch.set_facecolor(BG)
gs = gridspec.GridSpec(2, 2, left=0.04, right=0.97, top=0.90, bottom=0.08,
                       wspace=0.30, hspace=0.45,
                       width_ratios=[1.6, 1], height_ratios=[1, 0.72])

ax_g = fig.add_subplot(gs[:, 0])
ax_c = fig.add_subplot(gs[0, 1])
ax_b = fig.add_subplot(gs[1, 1])
for ax in [ax_g, ax_c, ax_b]:
    ax.set_facecolor(PANEL)
    for s in ax.spines.values(): s.set_edgecolor("#2C3E50")

n_edges = sum(1 for (a, b) in conflicts if a < b)
fig.text(0.5, 0.965, "Simulation d'une ferme intelligente",
         ha="center", fontsize=16, fontweight="bold", color=WHITE)
fig.text(0.5, 0.928, f"Minimisation de l'envy sur graphe  -  {n} animaux  -  {n_edges} rivalites",
         ha="center", fontsize=10, color=MID)

# ─── Dessin du graphe ────────────────────────────────────────────────────────
def draw_graph(ax, alloc, it):
    ax.clear(); ax.set_facecolor(PANEL)
    for s in ax.spines.values(): s.set_edgecolor("#2C3E50")
    env = compute_envy(alloc, rank, neigh, n)
    nc  = [RED if env[a] else GREEN for a in range(n)]
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=EDGE_C, width=1.8, alpha=0.6)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=nc,
                           node_size=900, edgecolors="#1a1a2e", linewidths=2)
    lbl = {a: f"a{a}\nr{alloc[a]}" for a in range(n)}
    nx.draw_networkx_labels(G, pos, labels=lbl, ax=ax,
                            font_size=7.5, font_color=WHITE, font_weight="bold")
    pk = mpatches.Patch(facecolor=GREEN, edgecolor="white", lw=0.5, label="Satisfait")
    pr = mpatches.Patch(facecolor=RED,   edgecolor="white", lw=0.5, label="En tension")
    ax.legend(handles=[pk, pr], loc="upper right", fontsize=9,
              framealpha=0.25, facecolor=PANEL, edgecolor="#2C3E50", labelcolor=WHITE)
    c_val = sum(env)
    ax.text(0.5, -0.03, f"C(S) = {c_val}   -   Iteration {it}",
            transform=ax.transAxes, ha="center", fontsize=11,
            color=GOLD, fontweight="bold")
    ax.set_title("Graphe de rivalites - Recherche locale en cours",
                 color=WHITE, fontsize=11, pad=8)
    ax.axis("off")

# ─── Courbe de cout ───────────────────────────────────────────────────────────
y_min = max(0, ls_cost - 1); y_max = g_cost + 1.5
ax_c.set_xlim(0, max(len(frames)-1, 1)); ax_c.set_ylim(y_min, y_max)
ax_c.set_title("Evolution du cout C(S)", color=WHITE, fontsize=10, pad=6)
ax_c.set_xlabel("Iteration", color=MID, fontsize=9)
ax_c.set_ylabel("Animaux en tension", color=MID, fontsize=9)
ax_c.tick_params(colors=MID, labelsize=8)
ax_c.grid(True, linestyle="--", alpha=0.2, color=MID)
ax_c.axhline(y=ls_cost, color=TEAL,   linestyle=":", lw=1.2, alpha=0.7)
ax_c.axhline(y=g_cost,  color=COL_SD, linestyle="--", lw=1, alpha=0.5)
ax_c.text(0.02, ls_cost+0.08, f"Optimum local = {ls_cost}",
          color=TEAL, fontsize=7.5, transform=ax_c.get_yaxis_transform())
ax_c.text(0.02, g_cost+0.08, f"Greedy = {g_cost}",
          color=COL_SD, fontsize=7.5, transform=ax_c.get_yaxis_transform())

line_c, = ax_c.plot([], [], color=COL_LS, lw=2.2, zorder=3)
dot_c,  = ax_c.plot([], [], 'o', color=GOLD, ms=7, zorder=4)

# ─── Barres (statiques) ──────────────────────────────────────────────────────
algos  = ["Greedy\n(SD)", "RSD\n(200 essais)", "LocalSearch\n(V1)", "ILS\n(amélioré)"]
values = [g_cost, rsd_cost, ls_cost, ils_cost]
colors = [COL_SD, COL_RSD, COL_LS, "#8E44AD"]
bars   = ax_b.bar(algos, values, color=colors, edgecolor="none", width=0.5, zorder=3)
ax_b.set_ylim(0, max(values)*1.4)
ax_b.set_title("Comparaison finale", color=WHITE, fontsize=10, pad=6)
ax_b.set_ylabel("C(S)", color=MID, fontsize=9)
ax_b.tick_params(axis="x", colors=WHITE, labelsize=8.5)
ax_b.tick_params(axis="y", colors=MID, labelsize=8)
ax_b.grid(axis="y", linestyle="--", alpha=0.2, color=MID)
for bar, val in zip(bars, values):
    ax_b.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
              str(val), ha="center", va="bottom",
              color=WHITE, fontsize=11, fontweight="bold")
if g_cost > 0:
    gain = round((1 - ils_cost/g_cost)*100)
    ax_b.text(0.5, 0.91, f"ILS : -{gain}% vs. Greedy",
              transform=ax_b.transAxes, ha="center",
              color=GOLD, fontsize=9, fontweight="bold")

# ─── Sous-echantillon pour fluidite ──────────────────────────────────────────
MAX_ANIM = 70
step = max(1, len(frames)//MAX_ANIM)
anim_idx = list(range(0, len(frames), step))
if anim_idx[-1] != len(frames)-1:
    anim_idx.append(len(frames)-1)

cx, cy = [], []

def animate(fi):
    ri = anim_idx[fi]
    alloc, c = frames[ri]
    draw_graph(ax_g, alloc, ri)
    cx.clear(); cy.clear()
    for k2 in range(ri+1):
        cx.append(k2); cy.append(frames[k2][1])
    line_c.set_data(cx, cy)
    dot_c.set_data([ri], [c])
    for t in ax_c.texts[:]: t.remove()
    ax_c.text(0.02, ls_cost+0.08, f"Optimum local = {ls_cost}",
              color=TEAL, fontsize=7.5, transform=ax_c.get_yaxis_transform())
    ax_c.text(0.02, g_cost+0.08, f"Greedy = {g_cost}",
              color=COL_SD, fontsize=7.5, transform=ax_c.get_yaxis_transform())
    if ri == 0:
        ax_c.text(0.5, 0.88, "Initialisation (Greedy)",
                  transform=ax_c.transAxes, ha="center",
                  color=GOLD, fontsize=8.5, fontstyle="italic")
    elif c <= ls_cost:
        ax_c.text(0.5, 0.88, "Convergence - optimum local atteint",
                  transform=ax_c.transAxes, ha="center",
                  color=GREEN, fontsize=8.5, fontstyle="italic")
    return line_c, dot_c

print("Generation de l'animation (~30s)...")
anim = FuncAnimation(fig, animate, frames=len(anim_idx),
                     interval=130, blit=False, repeat=False)

out_gif = os.path.join(here, "demo_animation.gif")
anim.save(out_gif, writer=PillowWriter(fps=8), dpi=100,
          savefig_kwargs={"facecolor": BG})
print(f"GIF sauvegarde : {out_gif}")

# ─── PNG etat final ──────────────────────────────────────────────────────────
final_alloc, final_cost = frames[-1]
draw_graph(ax_g, final_alloc, len(frames)-1)
line_c.set_data(list(range(len(frames))), [f[1] for f in frames])
dot_c.set_data([len(frames)-1], [final_cost])
out_png = os.path.join(here, "demo_final.png")
fig.savefig(out_png, dpi=150, facecolor=BG, bbox_inches="tight")
print(f"PNG final : {out_png}")
