"""Everything together: generator + weights + all 5 algorithms + metrics."""

import unittest

from src.maze import Maze, generate_maze, generate_weights, generate_random_walls
from src.utils import metrics
from src.utils.constants import ALGORITHM_NAMES
import helpers as h


class FullPipelineTests(unittest.TestCase):
    def test_all_algorithms_on_many_generated_mazes(self):
        for seed in range(25):
            for size in (7, 15, 25):
                maze, s, g = generate_maze(size, size, seed=seed, loop_ratio=0.15)
                weights = generate_weights(maze, seed=seed, protect=(s, g))
                best = h.reference_cost(maze, s, g, weights)
                results = metrics.compare_all(maze, s, g, weights, repeats=1)
                self.assertEqual([r["algorithm"] for r in results],
                                 list(ALGORITHM_NAMES))
                for r in results:
                    self.assertTrue(r["found"], (seed, size, r["algorithm"]))
                    h.assert_valid_path(self, maze, r["result"]["path"], s, g)
                    self.assertGreaterEqual(r["cost"], best)
                by = {r["algorithm"]: r for r in results}
                self.assertEqual(by["Dijkstra"]["cost"], best)
                self.assertEqual(by["A*"]["cost"], best)
                self.assertEqual(by["BFS"]["path_nodes"],
                                 min(r["path_nodes"] for r in results))

    def test_random_wall_maps(self):
        for seed in range(25):
            maze, s, g = generate_random_walls(15, 15, 0.3, seed=seed)
            results = metrics.compare_all(maze, s, g, repeats=1)
            self.assertTrue(all(r["found"] for r in results))

    def test_terrain_makes_weighted_algorithms_strictly_better_somewhere(self):
        wins = 0
        for seed in range(40):
            maze, s, g = generate_maze(21, 21, seed=seed, loop_ratio=0.4)
            weights = generate_weights(maze, density=0.5, seed=seed,
                                       protect=(s, g))
            by = {r["algorithm"]: r for r in
                  metrics.compare_all(maze, s, g, weights, repeats=1)}
            if by["Dijkstra"]["cost"] < by["BFS"]["cost"]:
                wins += 1
        self.assertGreater(wins, 0)

    def test_astar_visits_no_more_than_dijkstra_on_average(self):
        total_a = total_d = 0
        for seed in range(30):
            maze, s, g = generate_maze(25, 25, seed=seed, loop_ratio=0.3)
            by = {r["algorithm"]: r for r in
                  metrics.compare_all(maze, s, g, repeats=1)}
            total_a += by["A*"]["visited"]
            total_d += by["Dijkstra"]["visited"]
        self.assertLessEqual(total_a, total_d)

    def test_model_to_algorithms_round_trip(self):
        m = Maze(15, 15)
        m.generate("maze", seed=11, loop_ratio=0.12)
        m.add_terrain(seed=11)
        results = metrics.compare_all(m.grid, m.start, m.goal, m.weights, repeats=1)
        self.assertTrue(all(r["found"] for r in results))

    def test_blocked_maze_handled_by_every_algorithm(self):
        m = Maze(5, 5)
        for cell in ((0, 1), (1, 0), (1, 1)):
            m.toggle_wall(*cell)
        for r in metrics.compare_all(m.grid, m.start, m.goal, repeats=1):
            self.assertFalse(r["found"])
            self.assertIsNone(r["cost"])

    def test_wrapped_algorithms_untouched_interface(self):
        # the contract the GUI relies on
        maze, s, g = generate_maze(9, 9, seed=1)
        for name, fn in metrics.ALGORITHMS.items():
            out = fn(maze, s, g)
            self.assertEqual(set(out), {"visited", "path"}, name)


if __name__ == "__main__":
    unittest.main()
