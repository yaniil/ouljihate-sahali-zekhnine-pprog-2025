# algorithms/_solvers/mincostflow.py
# Détail interne — utilisé uniquement par dey2025_algo1.py.

from collections import deque
from typing import List, Tuple

INF = 10 ** 18


class MinCostMaxFlow:
    """
    Min-Cost Max-Flow par SPFA (Bellman-Ford en file).
    Utilisé pour le problème d'affectation (matching parfait à coût minimal).
    """

    def __init__(self, N: int):
        self.N     = N
        self.adj:  List[List[int]] = [[] for _ in range(N)]
        self.to:   List[int] = []
        self.cap:  List[int] = []
        self.cost: List[int] = []
        self.rev:  List[int] = []

    def add_edge(self, u: int, v: int, cap: int, cost: int) -> None:
        self.adj[u].append(len(self.to))
        self.to.append(v);   self.cap.append(cap);   self.cost.append(cost)
        self.rev.append(len(self.to))

        self.adj[v].append(len(self.to))
        self.to.append(u);   self.cap.append(0);     self.cost.append(-cost)
        self.rev.append(len(self.to) - 2)

    def min_cost_flow(self, s: int, t: int, maxf: int) -> Tuple[int, int]:
        flow = 0
        flow_cost = 0
        pi = [0] * self.N

        while flow < maxf:
            dist   = [INF] * self.N
            parent = [-1]  * self.N
            inq    = [False] * self.N

            dist[s] = 0
            q = deque([s])
            inq[s] = True

            while q:
                u = q.popleft()
                inq[u] = False
                for ei in self.adj[u]:
                    if self.cap[ei] <= 0:
                        continue
                    v           = self.to[ei]
                    cout_reduit = self.cost[ei] + pi[u] - pi[v]
                    nd          = dist[u] + cout_reduit
                    if nd < dist[v]:
                        dist[v]   = nd
                        parent[v] = ei
                        if not inq[v]:
                            q.append(v)
                            inq[v] = True

            if parent[t] == -1:
                break

            for i in range(self.N):
                if dist[i] < INF:
                    pi[i] += dist[i]

            addf = maxf - flow
            v = t
            while v != s:
                ei   = parent[v]
                addf = min(addf, self.cap[ei])
                v    = self.to[self.rev[ei]]

            v = t
            while v != s:
                ei = parent[v]
                self.cap[ei]           -= addf
                self.cap[self.rev[ei]] += addf
                flow_cost              += addf * self.cost[ei]
                v = self.to[self.rev[ei]]

            flow += addf

        return flow, flow_cost
