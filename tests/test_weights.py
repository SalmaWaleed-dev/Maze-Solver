import unittest

from src.maze import generate_maze, generate_weights, uniform_weights
from src.algorithms import dijkstra, astar


class WeightsTests(unittest.TestCase):
    def setUp(self):
        self.maze, self.start, self.goal = generate_maze(21, 21, seed=4,
                                                         loop_ratio=0.2)

    def test_shape_and_values(self):
        w = generate_weights(self.maze, density=0.4, seed=1)
        self.assertEqual(len(w), len(self.maze))
        self.assertEqual({len(r) for r in w}, {len(self.maze[0])})
        allowed = {1, 2, 3, 5, 8}
        self.assertTrue(all(v in allowed for r in w for v in r))

    def test_walls_stay_at_cost_one(self):
        w = generate_weights(self.maze, density=0.9, seed=1)
        for r, row in enumerate(self.maze):
            for c, cell in enumerate(row):
                if cell == 1:
                    self.assertEqual(w[r][c], 1)

    def test_protected_cells_stay_cheap(self):
        w = generate_weights(self.maze, density=1.0, seed=1,
                             protect=(self.start, self.goal))
        self.assertEqual(w[self.start[0]][self.start[1]], 1)
        self.assertEqual(w[self.goal[0]][self.goal[1]], 1)

    def test_density_zero_is_uniform_and_density_roughly_respected(self):
        self.assertEqual(generate_weights(self.maze, density=0.0, seed=1),
                         uniform_weights(self.maze))
        w = generate_weights(self.maze, density=0.3, seed=1)
        opens = [(r, c) for r, row in enumerate(self.maze)
                 for c, v in enumerate(row) if v == 0]
        rough = sum(w[r][c] > 1 for r, c in opens)
        self.assertGreaterEqual(rough, int(len(opens) * 0.3))

    def test_deterministic_by_seed(self):
        self.assertEqual(generate_weights(self.maze, seed=9),
                         generate_weights(self.maze, seed=9))
        self.assertNotEqual(generate_weights(self.maze, seed=9),
                            generate_weights(self.maze, seed=10))

    def test_accepted_by_weighted_algorithms(self):
        w = generate_weights(self.maze, seed=2, protect=(self.start, self.goal))
        self.assertTrue(dijkstra(self.maze, self.start, self.goal, w)["path"])
        self.assertTrue(astar(self.maze, self.start, self.goal, w)["path"])

    def test_bad_arguments(self):
        with self.assertRaises(ValueError):
            generate_weights(self.maze, density=2)
        with self.assertRaises(ValueError):
            generate_weights(self.maze, levels=(1, 2))
        with self.assertRaises(ValueError):
            generate_weights(self.maze, levels=())

    def test_all_walls_maze(self):
        maze = [[1, 1], [1, 1]]
        self.assertEqual(generate_weights(maze, seed=1), [[1, 1], [1, 1]])


if __name__ == "__main__":
    unittest.main()
