# sa.py
import math
import random
from typing import List, Dict, Tuple
from tsp_instance import TSPInstance


# ---------- Helpers ----------

def random_tour(n: int) -> List[int]:
    tour = list(range(n))
    random.shuffle(tour)
    return tour


def nearest_neighbour_tour(instance: TSPInstance) -> List[int]:
    """Greedy initial tour: start at 0, always go to nearest unvisited city."""
    n = instance.n
    dist = instance.dist
    unvisited = set(range(n))
    current = 0
    tour = [current]
    unvisited.remove(current)

    while unvisited:
        next_city = min(unvisited, key=lambda j: dist[current][j])
        tour.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    return tour


def two_opt_move(tour: List[int]) -> List[int]:
    """2-opt: reverse a random segment."""
    n = len(tour)
    i = random.randint(0, n - 2)
    j = random.randint(i + 1, n - 1)
    new_tour = tour[:]
    new_tour[i:j + 1] = reversed(new_tour[i:j + 1])
    return new_tour


# ---------- Main SA algorithm ----------

def simulated_annealing(instance: TSPInstance,
                        params: Dict) -> Tuple[List[int], float]:
    """
    Improved SA:
      - Greedy nearest-neighbour initial solution (default)
      - 2-opt neighbourhood
      - Temperature and iterations scale with problem size
    """

    n = instance.n

    # --- Parameters with sensible defaults ---
    init_method = params.get("init", "nearest")  # 'nearest' or 'random'

    # initial solution
    if init_method == "nearest":
        current = nearest_neighbour_tour(instance)
    else:
        current = random_tour(n)

    current_cost = instance.tour_length(current)

    # If T0 not provided, scale with average edge cost
    T0 = params.get("T0")
    if T0 is None:
        # Rough estimate: 10% of current cost
        T = 0.1 * current_cost
    else:
        T = T0

    alpha = params.get("alpha", 0.995)         # slower cooling by default
    iters_per_T = params.get("iters_per_T", 100 * n)
    Tmin = params.get("Tmin", 1e-3)

    best = current[:]
    best_cost = current_cost

    while T > Tmin:
        for _ in range(iters_per_T):
            candidate = two_opt_move(current)
            candidate_cost = instance.tour_length(candidate)
            delta = candidate_cost - current_cost

            if delta <= 0 or random.random() < math.exp(-delta / T):
                current = candidate
                current_cost = candidate_cost
                if current_cost < best_cost:
                    best = current[:]
                    best_cost = current_cost

        T *= alpha  # cool down

    return best, best_cost
