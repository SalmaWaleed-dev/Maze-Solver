import csv
import os
import tempfile
import unittest

from src.maze import generate_maze, generate_weights
from src.utils import metrics
import helpers as h


class PathCostTests(unittest.TestCase):
    def test_cost_rules(self):
        path = [(0, 0), (0, 1), (1, 1)]
        w = [[7, 2], [9, 5]]
        self.assertEqual(metrics.path_cost(path), 2)          # steps
        self.assertEqual(metrics.path_cost(path, w), 7)       # 2 + 5, start free
        self.assertEqual(metrics.path_cost([(0, 0)], w), 0)
        self.assertIsNone(metrics.path_cost([]))


class RunAlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.maze, self.s, self.g = generate_maze(15, 15, seed=1, loop_ratio=0.2)
        self.weights = generate_weights(self.maze, seed=1, protect=(self.s, self.g))

    def test_fields_and_types(self):
        r = metrics.run_algorithm("BFS", self.maze, self.s, self.g)
        for key in metrics.RESULT_FIELDS + ("result",):
            self.assertIn(key, r)
        self.assertTrue(r["found"])
        self.assertEqual(r["visited"], len(r["result"]["visited"]))
        self.assertEqual(r["path_nodes"], len(r["result"]["path"]))
        self.assertGreater(r["time_ms"], 0)

    def test_every_algorithm_runs(self):
        for name in metrics.ALGORITHMS:
            r = metrics.run_algorithm(name, self.maze, self.s, self.g, self.weights)
            self.assertEqual(r["algorithm"], name)
            self.assertTrue(r["found"], name)

    def test_cost_is_measured_on_real_terrain_for_everyone(self):
        for name in metrics.ALGORITHMS:
            r = metrics.run_algorithm(name, self.maze, self.s, self.g, self.weights)
            path = r["result"]["path"]
            self.assertEqual(r["cost"], sum(self.weights[a][b] for a, b in path[1:]))

    def test_weighted_algorithms_are_optimal_others_never_cheaper(self):
        results = {r["algorithm"]: r for r in
                   metrics.compare_all(self.maze, self.s, self.g, self.weights)}
        best = h.reference_cost(self.maze, self.s, self.g, self.weights)
        self.assertEqual(results["Dijkstra"]["cost"], best)
        self.assertEqual(results["A*"]["cost"], best)
        for name in ("BFS", "DFS", "Greedy"):
            self.assertGreaterEqual(results[name]["cost"], best)

    def test_terrain_changes_the_answer(self):
        # open 3x3: cheap detour around an expensive centre
        maze = [[0] * 3 for _ in range(3)]
        w = [[1, 1, 1], [1, 50, 1], [1, 1, 1]]
        dj = metrics.run_algorithm("Dijkstra", maze, (0, 0), (2, 2), w)
        self.assertEqual(dj["cost"], 4)
        self.assertNotIn((1, 1), dj["result"]["path"])

    def test_no_solution(self):
        r = metrics.run_algorithm("BFS", h.BLOCKED, (0, 0), (2, 2))
        self.assertFalse(r["found"])
        self.assertIsNone(r["cost"])
        self.assertEqual(r["path_nodes"], 0)

    def test_bad_arguments(self):
        with self.assertRaises(KeyError):
            metrics.run_algorithm("Nope", self.maze, self.s, self.g)
        with self.assertRaises(ValueError):
            metrics.run_algorithm("BFS", self.maze, self.s, self.g, repeats=0)

    def test_compare_all_order_and_subset(self):
        names = [r["algorithm"] for r in
                 metrics.compare_all(self.maze, self.s, self.g)]
        self.assertEqual(names, ["BFS", "DFS", "Dijkstra", "Greedy", "A*"])
        sub = metrics.compare_all(self.maze, self.s, self.g, names=["A*", "BFS"])
        self.assertEqual([r["algorithm"] for r in sub], ["A*", "BFS"])


class BenchmarkTests(unittest.TestCase):
    def test_rows_and_repeatability(self):
        kwargs = dict(sizes=(7, 11), mazes_per_size=2, repeats=1, seed=3)
        rows = metrics.benchmark(**kwargs)
        self.assertEqual(len(rows), 2 * 5)
        self.assertTrue(all(r["solved"] == 2 for r in rows))
        again = metrics.benchmark(**kwargs)
        strip = lambda rs: [{k: v for k, v in r.items() if k != "time_ms"} for r in rs]
        self.assertEqual(strip(rows), strip(again))     # same mazes every time

    def test_bigger_mazes_cost_more(self):
        rows = metrics.benchmark(sizes=(7, 21), mazes_per_size=3, repeats=1)
        for name in metrics.ALGORITHMS:
            small, big = [r for r in rows if r["algorithm"] == name]
            self.assertLess(small["visited"], big["visited"])

    def test_without_terrain_all_optimal_algorithms_agree(self):
        rows = metrics.benchmark(sizes=(11,), mazes_per_size=4, terrain=False,
                                 repeats=1)
        cost = {r["algorithm"]: r["cost"] for r in rows}
        self.assertEqual(cost["BFS"], cost["Dijkstra"])
        self.assertEqual(cost["BFS"], cost["A*"])


class CsvTests(unittest.TestCase):
    def test_round_trip(self):
        maze, s, g = generate_maze(11, 11, seed=1)
        results = metrics.compare_all(maze, s, g, repeats=1)
        with tempfile.TemporaryDirectory() as folder:
            path = metrics.to_csv(results, os.path.join(folder, "sub", "r.csv"),
                                  metrics.RESULT_FIELDS)
            with open(path, newline="") as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual([r["algorithm"] for r in rows],
                         [r["algorithm"] for r in results])
        self.assertNotIn("result", rows[0])


if __name__ == "__main__":
    unittest.main()
