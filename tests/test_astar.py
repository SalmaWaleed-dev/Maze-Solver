import unittest

from src.algorithms import astar, dijkstra
import helpers as h


class AStarTests(unittest.TestCase):
    def test_valid_path(self):
        r = astar(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        h.assert_valid_path(self, h.SIMPLE, r["path"], h.SIMPLE_START, h.SIMPLE_GOAL)

    def test_optimal_cost_unweighted_and_weighted(self):
        rng = h.rng(4)
        for weighted in (False, True):
            for _ in range(150):
                n = rng.choice([5, 9, 15])
                maze = h.random_maze(n, 0.2, rng)
                weights = h.random_weights(n, rng) if weighted else None
                goal = (n - 1, n - 1)
                r = astar(maze, (0, 0), goal, weights)
                expected = h.reference_cost(maze, (0, 0), goal, weights)
                if expected is None:
                    self.assertEqual(r["path"], [])
                else:
                    h.assert_valid_path(self, maze, r["path"], (0, 0), goal)
                    got = (len(r["path"]) - 1 if weights is None else
                           sum(weights[a][b] for a, b in r["path"][1:]))
                    self.assertEqual(got, expected)

    def test_expands_no_more_than_dijkstra_on_open_grid(self):
        n = 25
        maze = [[0] * n for _ in range(n)]
        a = astar(maze, (0, 0), (n - 1, n - 1))
        d = dijkstra(maze, (0, 0), (n - 1, n - 1))
        self.assertLessEqual(len(a["visited"]), len(d["visited"]))

    def test_no_solution(self):
        self.assertEqual(astar(h.BLOCKED, (0, 0), (2, 2))["path"], [])

    def test_zero_cost_cells_are_allowed(self):
        maze = [[0, 0], [0, 0]]
        weights = [[0, 0], [0, 0]]
        self.assertTrue(astar(maze, (0, 0), (1, 1), weights)["path"])


if __name__ == "__main__":
    unittest.main()
