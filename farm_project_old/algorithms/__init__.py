# algorithms/__init__.py — point d'entrée du package
# Ré-exporte tout pour que "from algorithms import ..." continue à fonctionner.

from .utils import build_rank, build_neighbors, cost
from .greedy import greedy_allocation
from .local_search import improve_allocation, improve_with_history
from .local_search_v2 import improve_allocation_v2
from .local_search_v3 import improve_allocation_v3
from .literature import serial_dictatorship, random_serial_dictatorship
from .envy2025 import build_preferred_sets_from_top_t, cost_2025
from .dey2025_algo1 import solve_dey2025_algo1
from .dey2025_algo2 import solve_dey2025_algo2

__all__ = [
    "build_rank", "build_neighbors", "cost",
    "greedy_allocation",
    "improve_allocation", "improve_with_history",
    "improve_allocation_v2",
    "improve_allocation_v3",
    "serial_dictatorship", "random_serial_dictatorship",
    "build_preferred_sets_from_top_t", "cost_2025",
    "solve_dey2025_algo1", "solve_dey2025_algo2",
]
