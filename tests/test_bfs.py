import unittest

from src.algorithms import bfs
import helpers as h


class BFSTests(unittest.TestCase):
    def test_finds_valid_path(self):
        r = bfs(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        h.assert_valid_path(self, h.SIMPLE, r["path"], h.SIMPLE_START, h.SIMPLE_GOAL)

    def test_path_is_shortest_in_steps(self):
        rng = h.rng(1)
        for _ in range(100):
            n = rng.choice([5, 9, 15])
            maze = h.random_maze(n, 0.25, rng)
            goal = (n - 1, n - 1)
            r = bfs(maze, (0, 0), goal)
            expected = h.reference_cost(maze, (0, 0), goal)
            if expected is None:
                self.assertEqual(r["path"], [])
            else:
                self.assertEqual(len(r["path"]) - 1, expected)

    def test_no_solution_returns_empty_path(self):
        r = bfs(h.BLOCKED, (0, 0), (2, 2))
        self.assertEqual(r["path"], [])

    def test_start_equals_goal(self):
        r = bfs(h.SIMPLE, (0, 0), (0, 0))
        self.assertEqual(r["path"], [(0, 0)])
        self.assertEqual(r["visited"], [])

    def test_visited_excludes_start_and_has_no_duplicates(self):
        r = bfs(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        self.assertNotIn(h.SIMPLE_START, r["visited"])
        self.assertEqual(len(r["visited"]), len(set(r["visited"])))

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            bfs([], (0, 0), (0, 0))
        with self.assertRaises(ValueError):
            bfs([[0, 1], [1, 0]], (0, 1), (1, 1))      # start is a wall
        with self.assertRaises(ValueError):
            bfs([[0, 2], [0, 0]], (0, 0), (1, 1))      # cell not 0/1
        with self.assertRaises(ValueError):
            bfs([[0, 0], [0]], (0, 0), (0, 1))         # not rectangular
        with self.assertRaises(ValueError):
            bfs([[0, 0], [0, 0]], (0, 0), (5, 5))      # goal outside


if __name__ == "__main__":
    unittest.main()
