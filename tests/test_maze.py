import unittest

from src.maze import Maze, generate_maze, generate_random_walls, add_loops
from src.maze.generator import is_solvable
from src.algorithms import bfs
import helpers as h


class MazeModelTests(unittest.TestCase):
    def test_defaults(self):
        m = Maze(5, 7)
        self.assertEqual((m.start, m.goal), ((0, 0), (4, 6)))
        self.assertTrue(all(v == 0 for row in m.grid for v in row))
        self.assertIsNone(m.weights)
        self.assertTrue(m.is_solvable())

    def test_toggle_wall_and_protected_cells(self):
        m = Maze(5, 5)
        self.assertTrue(m.toggle_wall(2, 2))
        self.assertTrue(m.is_wall(2, 2))
        self.assertTrue(m.toggle_wall(2, 2))
        self.assertFalse(m.is_wall(2, 2))
        self.assertFalse(m.toggle_wall(*m.start))
        self.assertFalse(m.toggle_wall(*m.goal))
        self.assertFalse(m.toggle_wall(-1, 0))
        self.assertFalse(m.toggle_wall(0, 99))

    def test_unsolvable_after_blocking(self):
        m = Maze(3, 3)
        m.toggle_wall(0, 1)
        m.toggle_wall(1, 0)
        self.assertFalse(m.is_solvable())

    def test_clear_removes_walls_and_terrain(self):
        m = Maze(7, 7)
        m.toggle_wall(3, 3)
        m.add_terrain(seed=1)
        m.clear()
        self.assertFalse(m.is_wall(3, 3))
        self.assertIsNone(m.weights)

    def test_generate_kinds_and_terrain_follow(self):
        m = Maze(15, 15)
        m.add_terrain(seed=1)
        m.generate("maze", seed=5)
        self.assertTrue(m.is_solvable())
        self.assertIsNotNone(m.weights)
        m.generate("random", seed=5)
        self.assertTrue(m.is_solvable())
        with self.assertRaises(ValueError):
            m.generate("nope")

    def test_generate_rejects_even_size_for_maze_kind(self):
        with self.assertRaises(ValueError):
            Maze(10, 10).generate("maze")

    def test_copy_is_independent(self):
        m = Maze(5, 5)
        m.add_terrain(seed=1)
        c = m.copy()
        c.grid[1][1] = 1
        c.weights[0][0] = 99
        self.assertEqual(m.grid[1][1], 0)
        self.assertNotEqual(m.weights[0][0], 99)


class GeneratorTests(unittest.TestCase):
    def test_always_solvable_and_corners_open(self):
        for seed in range(60):
            for size in (3, 5, 11, 15, 31):
                maze, s, g = generate_maze(size, size, seed=seed)
                self.assertEqual((s, g), ((0, 0), (size - 1, size - 1)))
                self.assertEqual(maze[0][0], 0)
                self.assertEqual(maze[size - 1][size - 1], 0)
                self.assertTrue(is_solvable(maze, s, g))

    def test_cells_are_zero_or_one_and_rectangular(self):
        maze, _, _ = generate_maze(9, 13, seed=1, loop_ratio=0.3)
        self.assertEqual({len(r) for r in maze}, {13})
        self.assertTrue(all(v in (0, 1) for r in maze for v in r))

    def test_same_seed_same_maze_different_seed_differs(self):
        a = generate_maze(21, 21, seed=7, loop_ratio=0.1)
        b = generate_maze(21, 21, seed=7, loop_ratio=0.1)
        c = generate_maze(21, 21, seed=8, loop_ratio=0.1)
        self.assertEqual(a, b)
        self.assertNotEqual(a[0], c[0])

    def test_even_sizes_round_up_to_odd(self):
        maze, _, goal = generate_maze(10, 12, seed=1)
        self.assertEqual((len(maze), len(maze[0])), (11, 13))
        self.assertEqual(goal, (10, 12))

    def test_perfect_maze_has_exactly_one_route(self):
        # a perfect maze is a tree: open cells - 1 == number of open links
        maze, _, _ = generate_maze(15, 15, seed=3, loop_ratio=0.0)
        cells = [(r, c) for r in range(15) for c in range(15) if maze[r][c] == 0]
        links = sum(1 for r, c in cells
                    for dr, dc in ((1, 0), (0, 1))
                    if r + dr < 15 and c + dc < 15 and maze[r + dr][c + dc] == 0)
        self.assertEqual(links, len(cells) - 1)

    def test_loops_open_more_cells_and_stay_solvable(self):
        base, s, g = generate_maze(21, 21, seed=2)
        looped, _, _ = generate_maze(21, 21, seed=2, loop_ratio=0.3)
        count = lambda m: sum(v == 0 for r in m for v in r)
        self.assertGreater(count(looped), count(base))
        self.assertTrue(is_solvable(looped, s, g))

    def test_add_loops_in_place_ratio_zero_changes_nothing(self):
        maze, _, _ = generate_maze(11, 11, seed=1)
        before = [r[:] for r in maze]
        add_loops(maze, 0.0, seed=1)
        self.assertEqual(maze, before)

    def test_bad_arguments(self):
        for args in ((2, 5), (5, 2)):
            with self.assertRaises(ValueError):
                generate_maze(*args)
        with self.assertRaises(ValueError):
            generate_maze(5, 5, loop_ratio=1.5)
        with self.assertRaises(ValueError):
            generate_random_walls(1, 5)
        with self.assertRaises(ValueError):
            generate_random_walls(5, 5, density=1.0)

    def test_random_walls_always_solvable_even_when_dense(self):
        for seed in range(40):
            maze, s, g = generate_random_walls(15, 15, density=0.6, seed=seed,
                                               max_tries=3)
            self.assertTrue(is_solvable(maze, s, g))
            self.assertTrue(bfs(maze, s, g)["path"])

    def test_is_solvable_edge_cases(self):
        self.assertFalse(is_solvable(h.BLOCKED, (0, 0), (2, 2)))
        self.assertFalse(is_solvable([[1, 0]], (0, 0), (0, 1)))   # start is wall
        self.assertTrue(is_solvable([[0]], (0, 0), (0, 0)))


if __name__ == "__main__":
    unittest.main()
