import unittest

from src.algorithms import greedy
import helpers as h


class GreedyTests(unittest.TestCase):
    def test_valid_path(self):
        r = greedy(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        h.assert_valid_path(self, h.SIMPLE, r["path"], h.SIMPLE_START, h.SIMPLE_GOAL)

    def test_complete_when_a_solution_exists(self):
        rng = h.rng(5)
        for _ in range(100):
            n = rng.choice([5, 9, 15])
            maze = h.random_maze(n, 0.3, rng)
            goal = (n - 1, n - 1)
            r = greedy(maze, (0, 0), goal)
            if h.reference_cost(maze, (0, 0), goal) is None:
                self.assertEqual(r["path"], [])
            else:
                h.assert_valid_path(self, maze, r["path"], (0, 0), goal)

    def test_explores_less_than_bfs_on_open_grid(self):
        from src.algorithms import bfs
        n = 21
        maze = [[0] * n for _ in range(n)]
        self.assertLess(len(greedy(maze, (0, 0), (n - 1, n - 1))["visited"]),
                        len(bfs(maze, (0, 0), (n - 1, n - 1))["visited"]))

    def test_no_solution(self):
        self.assertEqual(greedy(h.BLOCKED, (0, 0), (2, 2))["path"], [])


class HeuristicTests(unittest.TestCase):
    def test_distances(self):
        from src.utils.heuristics import manhattan_distance, euclidean_distance
        self.assertEqual(manhattan_distance((0, 0), (3, 4)), 7)
        self.assertEqual(euclidean_distance((0, 0), (3, 4)), 5)
        self.assertEqual(manhattan_distance((2, 2), (2, 2)), 0)


if __name__ == "__main__":
    unittest.main()
