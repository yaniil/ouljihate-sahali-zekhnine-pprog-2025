# algorithms/_solvers/bipartite_matching.py
# Détail interne — utilisé uniquement par dey2025_algo2.py.

from collections import deque
from typing import List, Tuple


def hopcroft_karp(adj: List[List[int]],
                  n_left: int, n_right: int) -> Tuple[int, List[int]]:
    """
    Hopcroft–Karp pour maximum matching biparti.
    - left  : 0..n_left-1  (agents)
    - right : 0..n_right-1 (maisons)
    adj[u] = liste des v accessibles depuis u

    Retourne (taille_matching, matchL) où matchL[u] = v ou -1.
    """
    INF    = 10 ** 9
    matchL = [-1] * n_left
    matchR = [-1] * n_right
    dist   = [0]  * n_left

    def bfs() -> bool:
        q = deque()
        for u in range(n_left):
            if matchL[u] == -1:
                dist[u] = 0
                q.append(u)
            else:
                dist[u] = INF

        found_free = False
        while q:
            u = q.popleft()
            for v in adj[u]:
                u2 = matchR[v]
                if u2 != -1 and dist[u2] == INF:
                    dist[u2] = dist[u] + 1
                    q.append(u2)
                if u2 == -1:
                    found_free = True
        return found_free

    def dfs(u: int) -> bool:
        for v in adj[u]:
            u2 = matchR[v]
            if u2 == -1 or (dist[u2] == dist[u] + 1 and dfs(u2)):
                matchL[u] = v
                matchR[v] = u
                return True
        dist[u] = INF
        return False

    matching = 0
    while bfs():
        for u in range(n_left):
            if matchL[u] == -1 and dfs(u):
                matching += 1

    return matching, matchL
