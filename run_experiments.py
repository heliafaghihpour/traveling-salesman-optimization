# run_experiments.py
import argparse
import time
from tsp_instance import generate_random_instance
from exact_solver import solve_exact
from sa import simulated_annealing
from aco import aco
from local_search import greedy_two_opt   # <-- third method


def run_on_instance(label: str,
                    n: int,
                    runs: int = 3,
                    compute_exact: bool = False,
                    seed: int = 0,
                    clustered: bool = True):
    layout = "clustered" if clustered else "uniform"
    print(f"\n=== {label} {layout} instance (n={n}) ===")

    # Choose number of clusters based on instance size
    cluster_count = 2 if n <= 10 else (4 if n <= 60 else 5)

    # Generate the cities: grouped in clusters or spread evenly
    instance = generate_random_instance(
        n=n,
        seed=seed,
        clustered=clustered,
        clusters=cluster_count,
        cluster_spread=120
    )

    # Exact solution only for small instance (for approximation ratios)
    opt_len = None
    if compute_exact:
        print("Computing exact optimal...")
        t0 = time.time()
        opt_tour, opt_len = solve_exact(instance)
        t1 = time.time()
        print(f"Optimal tour length: {opt_len:.2f}  (time: {t1 - t0:.4f} sec)")

    # ---------------- SA PARAMETERS ----------------
    # You can adjust these if runtime is too long.
    sa_params = {
        "init": "nearest",
        "alpha": 0.99,        # a bit faster cooling (was 0.995)
        "iters_per_T": 20 * n,  # fewer moves per temperature (was 100*n)
        "Tmin": 1e-2          # stop slightly earlier (was 1e-3)
    }

    # ---------------- ACO PARAMETERS ---------------
    aco_params = {
        "ants": n,
        "alpha": 1.0,
        "beta": 2.0,
        "rho": 0.5,
        "Q": 1.0,
        "tau0": 1.0,
        "iterations": 100,
    }

    sa_best = []
    aco_best = []
    ls_best = []   # Greedy + 2-opt local search

    for r in range(1, runs + 1):
        print(f"\nRun {r}:")

        # -------- Simulated Annealing --------
        t0 = time.time()
        sa_tour, sa_len = simulated_annealing(instance, sa_params)
        t1 = time.time()
        sa_time = t1 - t0
        print(f"  SA  best length: {sa_len:.2f}    (time: {sa_time:.4f} sec)")
        sa_best.append(sa_len)

        # -------- Ant Colony Optimization ----
        t0 = time.time()
        aco_tour, aco_len = aco(instance, aco_params)
        t1 = time.time()
        aco_time = t1 - t0
        print(f"  ACO best length: {aco_len:.2f}    (time: {aco_time:.4f} sec)")
        aco_best.append(aco_len)

        # -------- Greedy + 2-opt Local Search (third method) --------
        t0 = time.time()
        ls_tour, ls_len = greedy_two_opt(instance)
        t1 = time.time()
        ls_time = t1 - t0
        print(f"  LS  best length: {ls_len:.2f}    (time: {ls_time:.4f} sec)")
        ls_best.append(ls_len)

    # ------------- SUMMARY OVER RUNS -------------
    def summary(name, arr):
        best = min(arr)
        avg = sum(arr) / len(arr)
        print(f"{name}: best={best:.2f}, avg={avg:.2f}")

    print("\nSummary over runs:")
    summary("SA ", sa_best)
    summary("ACO", aco_best)
    summary("LS ", ls_best)

    # ------------- APPROXIMATION RATIOS (SMALL INSTANCE ONLY) -------------
    if opt_len is not None:
        sa_ratio = min(sa_best) / opt_len
        aco_ratio = min(aco_best) / opt_len
        ls_ratio = min(ls_best) / opt_len

        print("\nApproximation ratios (best run):")
        print(f"  SA  ratio: {sa_ratio:.4f}")
        print(f"  ACO ratio: {aco_ratio:.4f}")
        print(f"  LS  ratio: {ls_ratio:.4f}")


def main():
    parser = argparse.ArgumentParser(description="Compare TSP algorithms on random maps.")
    parser.add_argument("--layout", choices=["clustered", "uniform"], default="clustered",
                        help="how the cities are placed (default: clustered)")
    parser.add_argument("--quick", action="store_true",
                        help="skip the slow 150-city map")
    args = parser.parse_args()
    clustered = args.layout == "clustered"

    # Small instance: exact optimum + ratios
    run_on_instance(label="Small", n=10, runs=3, compute_exact=True, seed=0,
                    clustered=clustered)

    # Medium instance
    run_on_instance(label="Medium", n=60, runs=3, compute_exact=False, seed=1,
                    clustered=clustered)

    # Large instance
    if not args.quick:
        run_on_instance(label="Large", n=150, runs=3, compute_exact=False, seed=2,
                        clustered=clustered)


if __name__ == "__main__":
    main()
