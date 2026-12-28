# Traveling Salesman Optimization

Compares three ways of finding a short round trip through a set of cities, the classic Traveling Salesman Problem. On small maps the results are also measured against the exact best answer.

Written in Python using only the standard library, so there is nothing to install besides Python.

![Tours found on the same 60-city map](images/tours.png)

*Tours on the same 60-city clustered map. The grey one is a simple greedy route, shown for comparison.*

## Algorithms

- **Simulated annealing (SA):** starts from a greedy tour and reverses random sections. It sometimes accepts a longer tour to escape dead ends, and does so less often as it "cools".
- **Ant colony optimization (ACO):** simulated ants build tours, preferring short roads and roads that earlier ants marked as part of good tours.
- **Greedy + 2-opt local search (LS):** starts from a greedy tour and keeps applying the best section reversal until none makes it shorter.
- **Exact solver:** tries every possible order, so it is only practical for about 10 cities.

## Run it

Requires Python 3.10 or newer.

```bash
python run_experiments.py                   # clustered maps with 10, 60 and 150 cities
python run_experiments.py --layout uniform  # cities spread evenly instead
python run_experiments.py --quick           # skip the slow 150-city map
python -m unittest -v                       # run the tests
```

A full run takes about 5 minutes. With `--quick` it takes about 30 seconds.

## Results

Best tour length from 3 runs, where shorter is better. Bold marks the shortest.

| Map | Cities | SA | ACO | Greedy + 2-opt |
|---|---:|---:|---:|---:|
| Clustered | 10 | **2047.27** | 2054.99 | 2069.46 |
| Clustered | 60 | **5803.65** | 6049.49 | 6041.60 |
| Clustered | 150 | **6939.90** | 7558.86 | 7577.11 |
| Uniform | 10 | **2631.18** | **2631.18** | **2631.18** |
| Uniform | 60 | **6532.39** | 6963.78 | 6728.04 |
| Uniform | 150 | **9737.91** | 10231.55 | 9910.89 |

- **SA found the shortest tour on every map,** and matched the exact optimum on both 10-city maps.
- **Greedy + 2-opt was by far the fastest.** On 150 cities it took under 0.1 seconds, against more than 40 seconds per run for SA and ACO. Its tours were 2% to 9% longer than SA's on the same maps.
- **ACO came within 0.4% of the optimum** on the clustered 10-city map, but fell behind SA as the maps grew.

The maps use fixed random seeds, so they are the same every time. Running times depend on the computer.

## How the code is organised

| File | Role |
|---|---|
| `run_experiments.py` | Runs the comparison and prints the results |
| `tsp_instance.py` | Cities, distances and random map generation |
| `sa.py` | Simulated annealing and the greedy starting tour |
| `aco.py` | Ant colony optimization |
| `local_search.py` | Greedy + 2-opt local search |
| `exact_solver.py` | Brute-force exact solution |
| `test_tsp.py` | 6 unit tests |

## Limitations

- These are small experiments: one map per size and layout, with one set of parameters for each algorithm.
- SA recalculates the full tour length for every move. Calculating only the change would make it much faster.

## Authors

Made as a group project for an algorithms course at Bahçeşehir University:

- Helia Faghihpour
- Yasmin Suleyman
- Sasan Shafieimatanagh
