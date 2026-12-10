import unittest

from src.algorithms import dfs
import helpers as h


class DFSTests(unittest.TestCase):
    def test_finds_valid_path(self):
        r = dfs(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        h.assert_valid_path(self, h.SIMPLE, r["path"], h.SIMPLE_START, h.SIMPLE_GOAL)

    def test_solves_exactly_when_a_solution_exists(self):
        rng = h.rng(2)
        for _ in range(100):
            n = rng.choice([5, 9, 15])
            maze = h.random_maze(n, 0.3, rng)
            goal = (n - 1, n - 1)
            r = dfs(maze, (0, 0), goal)
            if h.reference_cost(maze, (0, 0), goal) is None:
                self.assertEqual(r["path"], [])
            else:
                h.assert_valid_path(self, maze, r["path"], (0, 0), goal)

    def test_no_solution(self):
        self.assertEqual(dfs(h.BLOCKED, (0, 0), (2, 2))["path"], [])

    def test_start_equals_goal(self):
        self.assertEqual(dfs(h.SIMPLE, (0, 0), (0, 0))["path"], [(0, 0)])

    def test_visited_has_no_duplicates(self):
        r = dfs(h.SIMPLE, h.SIMPLE_START, h.SIMPLE_GOAL)
        self.assertEqual(len(r["visited"]), len(set(r["visited"])))

    def test_deep_maze_does_not_hit_recursion_limit(self):
        n = 201                      # a 201x201 open grid
        maze = [[0] * n for _ in range(n)]
        r = dfs(maze, (0, 0), (n - 1, n - 1))
        self.assertTrue(r["path"])


if __name__ == "__main__":
    unittest.main()
