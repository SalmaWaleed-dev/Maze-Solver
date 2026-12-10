"""Performance metrics and algorithm comparison (Member 5).

The algorithm files stay untouched: this module wraps them, times them and
adds the numbers the GUI and the charts need.
"""

import statistics
import time

from ..algorithms import bfs, dfs, dijkstra, astar, greedy
from ..maze.generator import generate_maze
from ..maze.weights import generate_weights
from .constants import ALGORITHM_NAMES, WEIGHTED_ALGORITHMS

ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "Greedy": greedy,
    "A*": astar,
}

RESULT_FIELDS = ("algorithm", "found", "visited", "path_nodes", "cost", "time_ms")


def path_cost(path, weights=None):
    """Total cost of a path: the sum of the cost of every cell ENTERED.

    The start cell is free. Without weights every step costs 1, so the cost
    is len(path) - 1. An empty path (no solution) has cost None.
    """
    if not path:
        return None
    if weights is None:
        return len(path) - 1
    return sum(weights[r][c] for r, c in path[1:])


def run_algorithm(name, maze, start, goal, weights=None, repeats=1):
    """Run one algorithm and measure it.

    `weights` is passed only to Dijkstra and A* (the others ignore terrain by
    design), but the cost of EVERY path is measured on the real terrain, so
    BFS/DFS/Greedy show what ignoring the terrain costs them.

    time_ms is the best of `repeats` runs (least noisy). Returns a dict:
        algorithm, found, visited, path_nodes, cost, time_ms, result
    where `result` is the raw {"visited", "path"} dict from the algorithm.
    """
    if name not in ALGORITHMS:
        raise KeyError("Unknown algorithm: " + str(name))
    if repeats < 1:
        raise ValueError("repeats must be at least 1")

    function = ALGORITHMS[name]
    kwargs = {"weights": weights} if name in WEIGHTED_ALGORITHMS else {}

    best = None
    result = None
    for _ in range(repeats):
        started = time.perf_counter()
        result = function(maze, start, goal, **kwargs)
        elapsed = (time.perf_counter() - started) * 1000
        best = elapsed if best is None else min(best, elapsed)

    return {
        "algorithm": name,
        "found": bool(result["path"]),
        "visited": len(result["visited"]),
        "path_nodes": len(result["path"]),
        "cost": path_cost(result["path"], weights),
        "time_ms": best,
        "result": result,
    }


def compare_all(maze, start, goal, weights=None, repeats=3, names=None):
    """Run several algorithms on the same maze; returns a list of metric dicts
    in the fixed order BFS, DFS, Dijkstra, Greedy, A*."""
    names = ALGORITHM_NAMES if names is None else names
    return [run_algorithm(n, maze, start, goal, weights, repeats) for n in names]


def benchmark(sizes=(11, 21, 31, 41), mazes_per_size=5, loop_ratio=0.12,
              terrain=True, density=0.35, repeats=2, seed=0):
    """Average every algorithm over many generated mazes of growing size.

    The same mazes (same seeds) are used for all algorithms, so the comparison
    is fair. Returns one dict per (size, algorithm):
        size, algorithm, visited, path_nodes, cost, time_ms, solved
    (all numbers are means over the mazes that were solved).
    """
    rows = []
    for size in sizes:
        samples = {name: [] for name in ALGORITHM_NAMES}
        for i in range(mazes_per_size):
            s = seed + size * 1000 + i
            maze, start, goal = generate_maze(size, size, seed=s,
                                              loop_ratio=loop_ratio)
            weights = (generate_weights(maze, density, seed=s,
                                        protect=(start, goal))
                       if terrain else None)
            for r in compare_all(maze, start, goal, weights, repeats):
                samples[r["algorithm"]].append(r)

        for name in ALGORITHM_NAMES:
            found = [r for r in samples[name] if r["found"]]
            mean = lambda key: (statistics.fmean(r[key] for r in found)
                                if found else None)
            rows.append({
                "size": size,
                "algorithm": name,
                "visited": mean("visited"),
                "path_nodes": mean("path_nodes"),
                "cost": mean("cost"),
                "time_ms": mean("time_ms"),
                "solved": len(found),
            })
    return rows


def to_csv(rows, filename, fields=None):
    """Write metric dicts to a CSV file (also the table view for the charts)."""
    import csv
    import os

    fields = fields or [k for k in rows[0] if k != "result"]
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(filename, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return filename
