# exact_solver.py
import itertools
from typing import List, Tuple
from tsp_instance import TSPInstance

def solve_exact(instance: TSPInstance) -> Tuple[List[int], float]:
    n = instance.n
    cities = list(range(n))

    best_tour = None
    best_length = float("inf")

    # Fix city 0 as start to avoid duplicate cycles
    for perm in itertools.permutations(cities[1:]):  # all perms of 1..n-1
        tour = [0] + list(perm)
        length = instance.tour_length(tour)
        if length < best_length:
            best_length = length
            best_tour = tour

    return best_tour, best_length
