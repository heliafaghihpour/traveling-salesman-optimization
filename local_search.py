# local_search.py
from typing import List, Tuple
from tsp_instance import TSPInstance
from sa import nearest_neighbour_tour   # reuse your existing greedy tour


def _two_opt_swap(tour: List[int], i: int, k: int) -> List[int]:
    """
    Standard 2-opt swap:
    reverse the segment tour[i:k+1].
    """
    return tour[:i] + list(reversed(tour[i:k + 1])) + tour[k + 1:]


def two_opt_local_search(instance: TSPInstance,
                         tour: List[int]) -> List[int]:
    """
    Deterministic 2-opt local search:
    repeatedly applies the best improving 2-opt move
    until no improvement is possible.
    """
    n = instance.n
    dist = instance.dist
    improved = True

    while improved:
        improved = False
        best_delta = -1e-9  # ignore gains that are only rounding error
        best_i, best_k = -1, -1

        # Try all 2-opt moves (i, k). k reaches n - 1 so that the closing edge,
        # from the last city back to the first, can be improved too.
        for i in range(1, n - 1):
            for k in range(i + 1, n):
                a, b = tour[i - 1], tour[i]
                c, d = tour[k], tour[(k + 1) % n]

                # change in length if we replace (a,b) and (c,d) with (a,c) and (b,d)
                delta = (dist[a][c] + dist[b][d]) - (dist[a][b] + dist[c][d])

                if delta < best_delta:      # improvement
                    best_delta = delta
                    best_i, best_k = i, k
                    improved = True

        if improved and best_i != -1:
            tour = _two_opt_swap(tour, best_i, best_k)

    return tour


def greedy_two_opt(instance: TSPInstance) -> Tuple[List[int], float]:
    """
    Third method for the project:
      1) build a greedy nearest-neighbour tour,
      2) improve it with deterministic 2-opt local search.
    """
    # Step 1: greedy initial solution
    tour = nearest_neighbour_tour(instance)

    # Step 2: local search improvement
    tour = two_opt_local_search(instance, tour)

    cost = instance.tour_length(tour)
    return tour, cost
