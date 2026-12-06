# algorithms/__init__.py

from .utils import build_rank, build_neighbors, cost
from .greedy import greedy_allocation
from .literature import serial_dictatorship, random_serial_dictatorship
from .local_search import improve_allocation, improve_with_history
from .ils import improve_allocation_ils
from .envy2025 import build_preferred_sets_from_top_t, cost_2025
from .dey2025_algo1 import solve_dey2025_algo1
from .dey2025_algo2 import solve_dey2025_algo2

__all__ = [
    # Utilitaires
    "build_rank", "build_neighbors", "cost",
    # Algorithmes classiques
    "greedy_allocation",
    "serial_dictatorship", "random_serial_dictatorship",
    # Recherche locale
    "improve_allocation", "improve_with_history",
    "improve_allocation_ils",
    # Dey et al. 2025
    "build_preferred_sets_from_top_t", "cost_2025",
    "solve_dey2025_algo1", "solve_dey2025_algo2",
]
