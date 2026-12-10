import unittest

from src.algorithms import dijkstra
import helpers as h


class DijkstraTests(unittest.TestCase):
    def test_unweighted_equals_shortest_steps(self):
        r = dijkstra(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        h.assert_valid_path(self, h.SIMPLE, r["path"], h.SIMPLE_START, h.SIMPLE_GOAL)
        self.assertEqual(len(r["path"]) - 1,
                         h.reference_cost(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL))

    def test_prefers_cheap_detour(self):
        maze = [[0, 0, 0],
                [0, 0, 0]]
        weights = [[1, 9, 1],
                   [1, 1, 1]]
        r = dijkstra(maze, (0, 0), (0, 2), weights)
        self.assertEqual(r["path"], [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2)])

    def test_cost_matches_reference_on_random_weighted_mazes(self):
        rng = h.rng(3)
        for _ in range(150):
            n = rng.choice([5, 9, 15])
            maze = h.random_maze(n, 0.2, rng)
            weights = h.random_weights(n, rng)
            goal = (n - 1, n - 1)
            r = dijkstra(maze, (0, 0), goal, weights)
            expected = h.reference_cost(maze, (0, 0), goal, weights)
            if expected is None:
                self.assertEqual(r["path"], [])
            else:
                h.assert_valid_path(self, maze, r["path"], (0, 0), goal)
                self.assertEqual(sum(weights[a][b] for a, b in r["path"][1:]),
                                 expected)

    def test_no_solution(self):
        self.assertEqual(dijkstra(h.BLOCKED, (0, 0), (2, 2))["path"], [])

    def test_invalid_weights(self):
        maze = [[0, 0], [0, 0]]
        for bad in ([[1, 1]], [[1, -1], [1, 1]], [[1, float("inf")], [1, 1]],
                    [[1, "x"], [1, 1]]):
            with self.assertRaises(ValueError):
                dijkstra(maze, (0, 0), (1, 1), bad)


if __name__ == "__main__":
    unittest.main()
