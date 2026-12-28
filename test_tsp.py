"""Run with: python -m unittest -v"""
import random
import unittest

from aco import aco
from exact_solver import solve_exact
from local_search import greedy_two_opt
from sa import nearest_neighbour_tour, simulated_annealing
from tsp_instance import TSPInstance, generate_random_instance

SA_PARAMS = {"alpha": 0.9, "iters_per_T": 50, "Tmin": 0.1}
ACO_PARAMS = {"ants": 8, "iterations": 10}


class TSPTests(unittest.TestCase):
    def test_square_has_known_optimum(self):
        square = TSPInstance([(0, 0), (1, 1), (1, 0), (0, 1)])
        self.assertAlmostEqual(solve_exact(square)[1], 4.0)

    def test_every_method_returns_a_valid_tour(self):
        for clustered in (True, False):
            instance = generate_random_instance(20, seed=5, clustered=clustered)
            for tour, cost in (simulated_annealing(instance, SA_PARAMS),
                               aco(instance, ACO_PARAMS),
                               greedy_two_opt(instance)):
                self.assertEqual(sorted(tour), list(range(20)))
                self.assertAlmostEqual(cost, instance.tour_length(tour))

    def test_no_method_beats_the_exact_optimum(self):
        for seed in range(5):
            instance = generate_random_instance(7, seed=seed)
            _, optimum = solve_exact(instance)
            for _, cost in (simulated_annealing(instance, SA_PARAMS),
                            aco(instance, ACO_PARAMS),
                            greedy_two_opt(instance)):
                self.assertGreaterEqual(cost, optimum - 1e-6)

    def test_two_opt_leaves_no_improving_move(self):
        """Includes moves on the closing edge, from the last city to the first."""
        for seed in range(20):
            instance = generate_random_instance(25, seed=seed)
            tour, cost = greedy_two_opt(instance)
            start = instance.tour_length(nearest_neighbour_tour(instance))
            self.assertLessEqual(cost, start + 1e-6)
            for i in range(1, 24):
                for k in range(i + 1, 25):
                    swapped = tour[:i] + tour[i:k + 1][::-1] + tour[k + 1:]
                    self.assertGreaterEqual(instance.tour_length(swapped), cost - 1e-6)

    def test_same_seed_gives_same_map(self):
        for clustered in (True, False):
            first = generate_random_instance(30, seed=3, clustered=clustered)
            second = generate_random_instance(30, seed=3, clustered=clustered)
            self.assertEqual(first.coords, second.coords)

    def test_aco_handles_cities_in_the_same_place(self):
        random.seed(0)
        instance = TSPInstance([(5, 5)] * 4)
        self.assertEqual(aco(instance, ACO_PARAMS)[1], 0.0)


if __name__ == "__main__":
    unittest.main()
