import os
import tempfile
import unittest

try:
    import matplotlib  # noqa: F401
    HAVE_MPL = True
except ImportError:
    HAVE_MPL = False

from src.maze import generate_maze, generate_weights
from src.utils import metrics

PNG = b"\x89PNG\r\n\x1a\n"


@unittest.skipUnless(HAVE_MPL, "matplotlib not installed")
class ChartTests(unittest.TestCase):
    def test_comparison_chart_written_as_png(self):
        from src.utils import charts
        maze, s, g = generate_maze(15, 15, seed=1, loop_ratio=0.2)
        w = generate_weights(maze, seed=1, protect=(s, g))
        results = metrics.compare_all(maze, s, g, w, repeats=1)
        with tempfile.TemporaryDirectory() as folder:
            out = charts.save_comparison_chart(
                results, os.path.join(folder, "nested", "c.png"), "test")
            with open(out, "rb") as handle:
                self.assertEqual(handle.read(8), PNG)

    def test_comparison_chart_handles_unsolved_maze(self):
        from src.utils import charts
        blocked = [[0, 1, 0], [1, 1, 0], [0, 0, 0]]
        results = metrics.compare_all(blocked, (0, 2), (2, 0), repeats=1)
        results[0]["cost"] = None
        with tempfile.TemporaryDirectory() as folder:
            out = charts.save_comparison_chart(results, os.path.join(folder, "c.png"))
            self.assertTrue(os.path.getsize(out) > 0)

    def test_benchmark_chart_written(self):
        from src.utils import charts
        rows = metrics.benchmark(sizes=(7, 11), mazes_per_size=2, repeats=1)
        with tempfile.TemporaryDirectory() as folder:
            out = charts.save_benchmark_charts(rows, os.path.join(folder, "b.png"))
            with open(out, "rb") as handle:
                self.assertEqual(handle.read(8), PNG)

    def test_every_algorithm_has_its_own_fixed_colour(self):
        from src.utils import charts
        from src.utils.constants import ALGORITHM_NAMES
        self.assertEqual(set(charts.COLORS), set(ALGORITHM_NAMES))
        self.assertEqual(len(set(charts.COLORS.values())), len(ALGORITHM_NAMES))


if __name__ == "__main__":
    unittest.main()
