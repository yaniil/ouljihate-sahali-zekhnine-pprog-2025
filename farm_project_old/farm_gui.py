"""
farm_gui.py — Interface graphique interactive
Cliquez sur les boutons pour voir le graphe de chaque algorithme.

Usage :  python farm_gui.py [fichier_instance]
Défaut : instance_parfaite.txt
"""

import sys, os, random
import matplotlib
matplotlib.use("TkAgg")   # interface interactive (fenetre)
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.widgets as widgets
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
COL_ILS = "#8E44AD"

ALGO_COLORS = {
    "Greedy":      COL_SD,
    "RSD":         COL_RSD,
    "LocalSearch": COL_LS,
    "ILS":         COL_ILS,
}
ALGO_LABELS = {
    "Greedy":      "Greedy (SD)",
    "RSD":         "RSD (200 essais)",
    "LocalSearch": "LocalSearch V1",
    "ILS":         "ILS (amélioré)",
}

# ─── Lecture instance ────────────────────────────────────────────────────────
def read_instance(path):
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    idx = 0
    n, _ = map(int, lines[idx].split()); idx += 1
    prefs = []
    for _ in range(n): prefs.append(list(map(int, lines[idx].split()))); idx += 1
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
        for pos, r in enumerate(prefs[a]): rank[a][r] = pos
    return rank

def build_neigh(conflicts, n):
    neigh = [[] for _ in range(n)]
    for (a, b) in conflicts: neigh[a].append(b)
    return neigh

def compute_cost(alloc, rank, neigh, n):
    c = 0
    for a in range(n):
        p = rank[a][alloc[a]]
        for b in neigh[a]:
            if rank[a][alloc[b]] < p: c += 1; break
    return c

def compute_envy(alloc, rank, neigh, n):
    return [any(rank[a][alloc[b]] < rank[a][alloc[a]] for b in neigh[a])
            for a in range(n)]

# ─── Algorithmes ─────────────────────────────────────────────────────────────
def greedy(prefs, n):
    alloc = [-1]*n; used = set()
    for a in range(n):
        for r in prefs[a]:
            if r not in used: alloc[a] = r; used.add(r); break
    return alloc

def rsd(prefs, n, rank, neigh, trials=200, seed=0):
    random.seed(seed); base = list(range(n)); bc = n+1; ba = None
    history = []
    for _ in range(trials):
        random.shuffle(base); avail = set(range(n)); al = [-1]*n
        for a in base:
            for r in prefs[a]:
                if r in avail: al[a] = r; avail.remove(r); break
        c = compute_cost(al, rank, neigh, n)
        if c < bc: bc = c; ba = al[:]
        history.append(bc)
        if bc == 0: break
    return ba, bc, history

def local_search(prefs, n, rank, neigh, init, seed=42):
    random.seed(seed)
    current = init[:]; history = []
    env = [False]*n
    for a in range(n):
        p = rank[a][current[a]]
        env[a] = any(rank[a][current[b]] < p for b in neigh[a])
    current_cost = compute_cost(current, rank, neigh, n)
    best_alloc = current[:]; best_cost = current_cost
    history.append(current_cost)

    def aff(i, j):
        s = {i, j}
        for b in neigh[i]: s.add(b)
        for b in neigh[j]: s.add(b)
        return s

    def delta(i, j):
        s = aff(i, j); bf = sum(1 for a in s if env[a])
        current[i], current[j] = current[j], current[i]
        af = 0
        for a in s:
            p = rank[a][current[a]]
            for b in neigh[a]:
                if rank[a][current[b]] < p: af += 1; break
        current[i], current[j] = current[j], current[i]
        return af - bf

    def apply(i, j):
        nonlocal current_cost
        s = aff(i, j); current[i], current[j] = current[j], current[i]
        for a in s:
            p = rank[a][current[a]]
            ne = any(rank[a][current[b]] < p for b in neigh[a])
            if ne != env[a]: current_cost += 1 if ne else -1; env[a] = ne

    k = 200 if n <= 20 else 100
    stag = 0; lng = 0
    for _ in range(k):
        if best_cost == 0: break
        bp = []; bg = 0
        pairs = [(i,j) for i in range(n) for j in range(i+1,n)]
        if n > 30: pairs = random.sample(pairs, min(300, len(pairs)))
        for (i, j) in pairs:
            d = delta(i, j)
            if -d > bg: bg = -d; bp = [(i, j)]
            elif -d == bg and bg > 0: bp.append((i, j))
        if bp:
            i, j = random.choice(bp); apply(i, j); stag = 0; lng = 0
            if current_cost < best_cost: best_cost = current_cost; best_alloc = current[:]
        else: stag += 1; lng += 1
        if stag > 8:
            for (i, j) in pairs:
                if delta(i, j) <= 0: apply(i, j); best_cost = min(best_cost, current_cost)
            stag = 0
        history.append(current_cost)
        if lng > 4*n: break
    return best_alloc, best_cost, history

def ils(prefs, n, rank, neigh, g_alloc, restarts=10, seed=42):
    """
    ILS dont la courbe commence IDENTIQUE a LocalSearch.
    Apres convergence de LS, ILS continue avec des restarts.
    Les deux courbes partagent exactement le meme debut.
    """
    random.seed(seed)
    kick_k = max(2, n//5)

    # Premiere passe LS - exactement comme local_search standalone
    best_alloc, best_cost, first_hist = local_search(
        prefs, n, rank, neigh, g_alloc, seed=seed)

    # Histoire complete : commence identique a LS
    full_history = first_hist[:]

    # Restarts : on ajoute les iterations de chaque LS supplementaire
    for r in range(restarts):
        if best_cost == 0: break
        kicked = best_alloc[:]
        pairs = [(i,j) for i in range(n) for j in range(i+1,n)]
        for (i,j) in random.sample(pairs, min(kick_k, len(pairs))):
            kicked[i], kicked[j] = kicked[j], kicked[i]
        na, nc, restart_hist = local_search(
            prefs, n, rank, neigh, kicked, seed=r)
        # Chaque iteration du restart : afficher le meilleur connu
        for v in restart_hist:
            full_history.append(min(v, best_cost))
        if nc < best_cost:
            best_cost = nc; best_alloc = na[:]

    return best_alloc, best_cost, full_history

# ─── Chargement ──────────────────────────────────────────────────────────────
INSTANCE_FILE = sys.argv[1] if len(sys.argv) > 1 else "instance_parfaite.txt"
here = os.path.dirname(os.path.abspath(__file__))
path = INSTANCE_FILE if os.path.exists(INSTANCE_FILE) \
       else os.path.join(here, INSTANCE_FILE)

print(f"Chargement : {path}")
n, prefs, conflicts = read_instance(path)
rank  = build_rank(prefs, n)
neigh = build_neigh(conflicts, n)

print("Calcul des algorithmes (patience)...")
g_alloc  = greedy(prefs, n)
g_cost   = compute_cost(g_alloc, rank, neigh, n)
print(f"  Greedy     : C = {g_cost}")

rsd_alloc, rsd_cost, rsd_history = rsd(prefs, n, rank, neigh, trials=200, seed=0)
print(f"  RSD        : C = {rsd_cost}")

ls_alloc, ls_cost, ls_history = local_search(prefs, n, rank, neigh, g_alloc, seed=42)
print(f"  LocalSearch: C = {ls_cost}")

ils_alloc, ils_cost, ils_history = ils(prefs, n, rank, neigh, g_alloc, restarts=10, seed=42)
# Etirer les checkpoints ILS sur la meme longueur que ls_history
# Chaque checkpoint = apres une phase complete (1 LS run)
# On repete chaque valeur proportionnellement
def expand_checkpoints(ckpts, target_len):
    """Etire une liste de checkpoints sur target_len points."""
    result = []
    n_ck = len(ckpts)
    for idx in range(target_len):
        ck_idx = min(int(idx * (n_ck-1) / max(target_len-1, 1)), n_ck-1)
        result.append(ckpts[ck_idx])
    return result
print(f"  ILS        : C = {ils_cost}")

# Dictionnaire des résultats
ALGOS = {
    "Greedy":      (g_alloc,   g_cost),
    "RSD":         (rsd_alloc, rsd_cost),
    "LocalSearch": (ls_alloc,  ls_cost),
    "ILS":         (ils_alloc, ils_cost),
}

# ─── NetworkX layout ─────────────────────────────────────────────────────────
G = nx.Graph()
G.add_nodes_from(range(n))
for (a, b) in conflicts:
    if a < b: G.add_edge(a, b)
pos = nx.spring_layout(G, seed=42, k=1.8)

# ─── Figure ──────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(15, 8.5), facecolor=BG)
fig.patch.set_facecolor(BG)

gs = gridspec.GridSpec(3, 2,
    left=0.03, right=0.97, top=0.88, bottom=0.12,
    wspace=0.28, hspace=0.45,
    width_ratios=[1.6, 1],
    height_ratios=[1, 0.55, 0.08])

ax_g  = fig.add_subplot(gs[:2, 0])   # graphe (gauche)
ax_c  = fig.add_subplot(gs[0, 1])    # courbe cout (haut droite)
ax_b  = fig.add_subplot(gs[1, 1])    # barres (bas droite)

for ax in [ax_g, ax_c, ax_b]:
    ax.set_facecolor(PANEL)
    for s in ax.spines.values(): s.set_edgecolor("#2C3E50")

n_edges = sum(1 for (a,b) in conflicts if a < b)
fig.text(0.5, 0.96, "Simulation d'une ferme intelligente",
         ha="center", fontsize=16, fontweight="bold", color=WHITE)
fig.text(0.5, 0.925,
         f"Minimisation de l'envy sur graphe  ·  {n} animaux  ·  {n_edges} rivalités",
         ha="center", fontsize=10, color=MID)

# ─── Courbe de cout ──────────────────────────────────────────────────────────
# LS et ILS partagent le meme debut (meme historique pour les 1eres iterations)
# ILS est plus long : on etend LS avec une ligne plate, ILS continue de descendre
ls_len  = len(ls_history)
ils_len = len(ils_history)
total   = max(ls_len, ils_len)

# LS etendu : plat apres convergence
ls_extended  = ls_history  + [ls_cost]  * (total - ls_len)
# ILS : deja complet
ils_extended = ils_history + [ils_cost] * (total - ils_len)

# RSD : etirer sur total
def scale_x(h, target):
    if len(h) <= 1: return [0, target-1], [h[0], h[-1]]
    return [int(i*(target-1)/(len(h)-1)) for i in range(len(h))], list(h)

ax_c.plot([0, total-1], [g_cost, g_cost],
          color=COL_SD, lw=2, label=f"Greedy = {g_cost}")
xs_rsd, ys_rsd = scale_x(rsd_history, total)
ax_c.plot(xs_rsd, ys_rsd, color=COL_RSD, lw=2, label=f"RSD = {rsd_cost}")
ax_c.plot(range(total), ls_extended,  color=COL_LS,  lw=2.2, label=f"LocalSearch = {ls_cost}")
ax_c.plot(range(total), ils_extended, color=COL_ILS, lw=2.2, label=f"ILS = {ils_cost}")

# Ligne verticale : separateur LS / restarts ILS
ax_c.axvline(x=ls_len-1, color=WHITE, lw=0.8, ls=':', alpha=0.35)
ax_c.text(ls_len, (g_cost+ls_cost)//2, 'restarts ILS →',
          color=WHITE, fontsize=7, alpha=0.55)

ax_c.set_title("Evolution du cout — tous les algorithmes", color=WHITE, fontsize=10, pad=6)
ax_c.set_xlabel("Iteration", color=MID, fontsize=9)
ax_c.set_ylabel("C(S)", color=MID, fontsize=9)
ax_c.tick_params(colors=MID, labelsize=8)
ax_c.grid(True, ls="--", alpha=0.2, color=MID)
leg = ax_c.legend(fontsize=8, framealpha=0.3, facecolor=PANEL,
                  edgecolor="#2C3E50", labelcolor=WHITE, loc="upper right")

# Marqueur mobile (algo selectionne)
cost_marker, = ax_c.plot([], [], 'o', ms=10, zorder=5)



# ─── Barres de comparaison (statiques) ───────────────────────────────────────
algo_names = list(ALGOS.keys())
vals = [ALGOS[a][1] for a in algo_names]
bar_cols = [ALGO_COLORS[a] for a in algo_names]
bar_labels = [ALGO_LABELS[a] for a in algo_names]
bars = ax_b.bar(bar_labels, vals, color=bar_cols, edgecolor="none", width=0.5, zorder=3)
ax_b.set_ylim(0, max(vals)*1.45)
ax_b.set_title("Comparaison des algorithmes", color=WHITE, fontsize=10, pad=6)
ax_b.set_ylabel("C(S)", color=MID, fontsize=9)
ax_b.tick_params(axis="x", colors=WHITE, labelsize=8)
ax_b.tick_params(axis="y", colors=MID, labelsize=8)
ax_b.grid(axis="y", ls="--", alpha=0.2, color=MID)
for bar, val in zip(bars, vals):
    ax_b.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2,
              str(val), ha="center", va="bottom",
              color=WHITE, fontsize=11, fontweight="bold")
if g_cost > 0:
    gain = round((1 - ils_cost/g_cost)*100)
    ax_b.text(0.5, 0.90, f"ILS : -{gain}% vs. Greedy",
              transform=ax_b.transAxes, ha="center",
              color=GOLD, fontsize=9, fontweight="bold")

# Surbrillance de la barre active
bar_highlights = []
for bar in bars:
    hl, = ax_b.plot([], [], lw=0)   # placeholder
    bar_highlights.append(hl)

# ─── Dessin du graphe ────────────────────────────────────────────────────────
current_algo = ["Greedy"]   # liste pour mutabilité dans closures

def draw_graph(algo_name):
    alloc, c = ALGOS[algo_name]
    color     = ALGO_COLORS[algo_name]
    env       = compute_envy(alloc, rank, neigh, n)
    n_tense   = sum(env)

    ax_g.clear()
    ax_g.set_facecolor(PANEL)
    for s in ax_g.spines.values(): s.set_edgecolor("#2C3E50")

    node_colors = [RED if env[a] else color for a in range(n)]
    nx.draw_networkx_edges(G, pos, ax=ax_g, edge_color=EDGE_C, width=1.8, alpha=0.6)
    nx.draw_networkx_nodes(G, pos, ax=ax_g, node_color=node_colors,
                           node_size=900, edgecolors="#1a1a2e", linewidths=2)
    lbl = {a: f"a{a}\nr{alloc[a]}" for a in range(n)}
    nx.draw_networkx_labels(G, pos, labels=lbl, ax=ax_g,
                            font_size=7.5, font_color=WHITE, font_weight="bold")

    pk = mpatches.Patch(facecolor=color, edgecolor="white", lw=0.5,
                        label=f"Satisfait ({n - n_tense})")
    pr = mpatches.Patch(facecolor=RED, edgecolor="white", lw=0.5,
                        label=f"En tension ({n_tense})")
    ax_g.legend(handles=[pk, pr], loc="upper right", fontsize=9,
                framealpha=0.25, facecolor=PANEL, edgecolor="#2C3E50",
                labelcolor=WHITE)

    ax_g.text(0.5, -0.03,
              f"C(S) = {c}",
              transform=ax_g.transAxes, ha="center",
              fontsize=13, color=GOLD, fontweight="bold")
    ax_g.set_title(f"Graphe de rivalités — {ALGO_LABELS[algo_name]}",
                   color=color, fontsize=11, pad=8)
    ax_g.axis("off")

    # Marqueur sur la courbe
    algo_idx = list(ALGOS.keys()).index(algo_name)
    if algo_name == "LocalSearch":
        x_mark = len(ls_history)-1
        y_mark = ls_cost
    elif algo_name == "Greedy":
        x_mark = 0; y_mark = g_cost
    elif algo_name == "RSD":
        x_mark = len(ls_history)//2; y_mark = rsd_cost
    else:
        x_mark = len(ls_history)-1; y_mark = ils_cost
    cost_marker.set_data([x_mark], [y_mark])
    cost_marker.set_color(color)
    cost_marker.set_markersize(12)
    cost_marker.set_markeredgecolor(WHITE)
    cost_marker.set_markeredgewidth(1.5)

    # Surbrillance barre active
    for i, bar in enumerate(bars):
        bar.set_edgecolor(WHITE if i == algo_idx else "none")
        bar.set_linewidth(2.5 if i == algo_idx else 0)

# ─── Boutons ─────────────────────────────────────────────────────────────────
btn_axes = []
btn_objs = []
algo_keys = list(ALGOS.keys())
n_btns = len(algo_keys)
btn_w = 0.15; btn_h = 0.055; btn_gap = 0.01
total_w = n_btns * btn_w + (n_btns-1) * btn_gap
x_start = (1 - total_w) / 2

for i, name in enumerate(algo_keys):
    ax_btn = fig.add_axes([x_start + i*(btn_w+btn_gap), 0.025, btn_w, btn_h])
    color = ALGO_COLORS[name]
    btn = widgets.Button(ax_btn, ALGO_LABELS[name],
                         color=PANEL, hovercolor=color)
    btn.label.set_color(WHITE)
    btn.label.set_fontsize(9)
    btn.label.set_fontweight("bold")
    # Bordure colorée
    for spine in ax_btn.spines.values():
        spine.set_edgecolor(color)
        spine.set_linewidth(2)
    btn_axes.append(ax_btn)
    btn_objs.append(btn)

def make_callback(name):
    def callback(event):
        current_algo[0] = name
        draw_graph(name)
        # Mettre à jour la couleur des boutons
        for i, (bax, btn, key) in enumerate(zip(btn_axes, btn_objs, algo_keys)):
            c = ALGO_COLORS[key]
            if key == name:
                bax.set_facecolor(c)
                btn.ax.set_facecolor(c)
            else:
                bax.set_facecolor(PANEL)
                btn.ax.set_facecolor(PANEL)
        fig.canvas.draw_idle()
    return callback

for btn, name in zip(btn_objs, algo_keys):
    btn.on_clicked(make_callback(name))

# Label instructions
fig.text(0.5, 0.005,
         "Cliquez sur un algorithme pour voir son graphe de rivalités",
         ha="center", fontsize=9, color=MID, style="italic")

# ─── Affichage initial : Greedy ──────────────────────────────────────────────
draw_graph("Greedy")

print("\nFenêtre ouverte — cliquez sur les boutons pour changer d'algorithme.")
print("Fermez la fenêtre pour quitter.")
plt.show()
