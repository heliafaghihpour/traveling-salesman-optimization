import math
import random
from typing import List, Tuple

class TSPInstance:
    def __init__(self, coords: List[Tuple[float, float]]):
        self.coords = coords
        self.n = len(coords)
        self.dist = self._build_distance_matrix()

    def _build_distance_matrix(self):
        n = self.n
        dist = [[0.0] * n for _ in range(n)]
        for i in range(n):
            x1, y1 = self.coords[i]
            for j in range(n):
                if i == j:
                    continue
                x2, y2 = self.coords[j]
                dist[i][j] = math.hypot(x1 - x2, y1 - y2)
        return dist

    def tour_length(self, tour: List[int]) -> float:
        total = 0.0
        for i in range(len(tour)):
            j = (i + 1) % len(tour)
            total += self.dist[tour[i]][tour[j]]
        return total


def generate_random_instance(n: int,
                             seed: int = None,
                             max_coord: int = 1000,
                             clustered: bool = False,
                             clusters: int = 4,
                             cluster_spread: int = 120) -> TSPInstance:
    """
    Generate either:
    - Uniform random cities (clustered=False)
    - Clustered cities (clustered=True)
    """

    if seed is not None:
        random.seed(seed)

    coords = []

    # -------------------------------
    # MODE 1: Uniform Random (Default)
    # -------------------------------
    if not clustered:
        for _ in range(n):
            x = random.randint(0, max_coord)
            y = random.randint(0, max_coord)
            coords.append((x, y))
        return TSPInstance(coords)

    # -------------------------------
    # MODE 2: CLUSTERED INSTANCE
    # -------------------------------

    # Choose random cluster centers
    centers = [
        (random.randint(0, max_coord), random.randint(0, max_coord))
        for _ in range(clusters)
    ]

    # Assign each city to a cluster and generate coordinates around it
    for _ in range(n):
        cx, cy = random.choice(centers)

        # Gaussian noise around center
        x = int(random.gauss(cx, cluster_spread))
        y = int(random.gauss(cy, cluster_spread))

        # Clamp to valid area
        x = max(0, min(max_coord, x))
        y = max(0, min(max_coord, y))

        coords.append((x, y))

    return TSPInstance(coords)
