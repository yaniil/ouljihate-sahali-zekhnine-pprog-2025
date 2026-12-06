# experiments/compare.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from instance_io import read_instance
from algorithms import greedy_allocation, improve_allocation, random_serial_dictatorship


def compare_algorithms(filename: str, k=1000, seed=0):
    inst = read_instance(filename)

    g   = greedy_allocation(inst)
    ls  = improve_allocation(inst, g, k=k, seed=seed)
    rsd = random_serial_dictatorship(inst, trials=300, seed=seed)

    print(f"=== {filename} ===")
    print(f"Greedy      cost={g.cost}  alloc={g.allocation}")
    print(f"LocalSearch cost={ls.cost} alloc={ls.allocation}")
    print(f"RSD         cost={rsd.cost} alloc={rsd.allocation}")
