# aco.py
import random
from typing import List, Dict, Tuple
from tsp_instance import TSPInstance


def _initialize_pheromone(n: int, tau0: float) -> List[List[float]]:
    """Initialize pheromone matrix with constant value tau0."""
    return [[tau0 for _ in range(n)] for _ in range(n)]


def _construct_tour(instance: TSPInstance,
                    tau: List[List[float]],
                    alpha: float,
                    beta: float) -> List[int]:
    """
    Build one ant tour using the standard ACO transition rule.

    - Uses pheromone matrix tau and heuristic eta = 1 / distance.
    - Includes protection against division by zero when distance == 0.
    """
    n = instance.n
    dist = instance.dist
    unvisited = set(range(n))

    # You can choose either a fixed start (0) or random start.
    # current = 0
    current = random.randrange(n)

    tour = [current]
    unvisited.remove(current)

    EPS = 1e-9  # small value to avoid division by zero

    while unvisited:
        probs: List[Tuple[int, float]] = []
        denom = 0.0

        for j in unvisited:
            d = dist[current][j]
            if d == 0.0:
                d = EPS  # avoid division by zero

            tau_ij = tau[current][j] ** alpha
            eta_ij = (1.0 / d) ** beta
            val = tau_ij * eta_ij
            probs.append((j, val))
            denom += val

        # If all values are zero (extremely unlikely), choose random next city
        if denom == 0.0:
            next_city = random.choice(list(unvisited))
        else:
            r = random.random() * denom
            cumulative = 0.0
            next_city = None
            for j, val in probs:
                cumulative += val
                if r <= cumulative:
                    next_city = j
                    break

            # Fallback safety (should not happen)
            if next_city is None:
                next_city = random.choice(list(unvisited))

        tour.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    return tour


def aco(instance: TSPInstance, params: Dict) -> Tuple[List[int], float]:
    """
    Simple ACO for TSP.

    Parameters in params dict:
        ants        : number of ants (default = n)
        alpha       : pheromone importance (default = 1.0)
        beta        : heuristic importance (default = 2.0)
        rho         : evaporation rate in (0,1) (default = 0.5)
        Q           : pheromone deposit factor (default = 1.0)
        tau0        : initial pheromone value (default = 1.0)
        iterations  : number of iterations (default = 100)

    Returns:
        (best_tour, best_cost)
    """
    n = instance.n

    ants = params.get("ants", n)
    alpha = params.get("alpha", 1.0)
    beta = params.get("beta", 2.0)
    rho = params.get("rho", 0.5)
    Q = params.get("Q", 1.0)
    tau0 = params.get("tau0", 1.0)
    iterations = params.get("iterations", 100)

    # Initialize pheromone matrix
    tau = _initialize_pheromone(n, tau0)

    best_tour: List[int] | None = None
    best_cost: float = float("inf")

    for _ in range(iterations):
        ants_tours: List[List[int]] = []
        ants_costs: List[float] = []

        # --- Construct tours for all ants ---
        for _ in range(ants):
            tour = _construct_tour(instance, tau, alpha, beta)
            cost = instance.tour_length(tour)
            ants_tours.append(tour)
            ants_costs.append(cost)

            if cost < best_cost:
                best_cost = cost
                best_tour = tour[:]

        # --- Evaporation ---
        for i in range(n):
            for j in range(n):
                tau[i][j] *= (1.0 - rho)

        # --- Pheromone deposit from all ants ---
        for tour, cost in zip(ants_tours, ants_costs):
            deposit = Q / max(cost, 1e-9)  # cost is 0 if all cities coincide
            for i in range(n):
                j = (i + 1) % n
                a = tour[i]
                b = tour[j]
                tau[a][b] += deposit
                tau[b][a] += deposit

    # best_tour should never be None here, but add a fallback
    if best_tour is None:
        best_tour = list(range(n))
        best_cost = instance.tour_length(best_tour)

    return best_tour, best_cost
