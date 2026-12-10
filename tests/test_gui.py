"""Headless end-to-end test of the Pygame application (no window opens)."""

import os
import tempfile
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

try:
    import pygame
    HAVE_PYGAME = True
except ImportError:
    HAVE_PYGAME = False

try:
    import matplotlib  # noqa: F401
    HAVE_MPL = True
except ImportError:
    HAVE_MPL = False


@unittest.skipUnless(HAVE_PYGAME, "pygame not installed")
class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((1000, 750))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        from src.visualization.window import App
        self.app = App(self.screen)
        self.app.screen_name = "game"

    def click(self, rect):
        self.app.handle_click(rect.center)

    def finish_animation(self):
        for _ in range(2000):
            self.app.update(100)
            if self.app.animation.finished:
                return
        self.fail("animation never finished")

    # -- navigation ---------------------------------------------------------
    def test_menu_navigation_and_exit(self):
        from src.visualization import controls as c
        self.app.screen_name = "menu"
        self.click(c.INSTRUCTIONS_BUTTON)
        self.assertEqual(self.app.screen_name, "instructions")
        self.click(c.BACK_BUTTON)
        self.assertEqual(self.app.screen_name, "menu")
        self.click(c.START_BUTTON)
        self.assertEqual(self.app.screen_name, "game")
        self.click(c.HOME_BUTTON)
        self.assertEqual(self.app.screen_name, "menu")
        self.click(c.EXIT_BUTTON)
        self.assertFalse(self.app.running)

    def test_every_screen_draws(self):
        for name in ("menu", "instructions", "game", "compare"):
            self.app.screen_name = name
            self.app.compare_results = []
            self.app.draw((10, 10))

    # -- algorithms ---------------------------------------------------------
    def test_every_algorithm_button_runs_and_finishes(self):
        from src.visualization import controls as c
        for name, rect in c.ALGORITHM_BUTTONS:
            self.click(rect)
            self.assertEqual(self.app.selected, name)
            self.assertTrue(self.app.animation.running)
            self.finish_animation()
            self.assertEqual(self.app.status, name + " finished")
            self.assertEqual(self.app.animation.shown_path[-1], self.app.maze.goal)
            self.app.draw()

    def test_stats_shown_after_run(self):
        from src.visualization import controls as c
        self.click(c.ALGORITHM_BUTTONS[0][1])
        state = self.app.dashboard_state()
        self.assertNotEqual(state["cost"], "-")
        self.assertNotEqual(state["time"], "-")
        self.assertGreater(state["path"], 0)

    def test_blocked_maze_refuses_to_run(self):
        from src.visualization import controls as c
        for cell in ((0, 1), (1, 0)):
            self.app.maze.grid[cell[0]][cell[1]] = 1
        self.click(c.ALGORITHM_BUTTONS[0][1])
        self.assertIsNone(self.app.selected)
        self.assertIn("No solution", self.app.status)

    def test_broken_algorithm_result_is_reported_not_crashed(self):
        from src.utils import metrics
        from src.visualization import controls as c
        original = metrics.ALGORITHMS["BFS"]
        metrics.ALGORITHMS["BFS"] = lambda m, s, g: {"visited": [(99, 99)], "path": []}
        try:
            self.click(c.ALGORITHM_BUTTONS[0][1])
        finally:
            metrics.ALGORITHMS["BFS"] = original
        self.assertIn("Algorithm error", self.app.status)
        self.assertIsNone(self.app.selected)

    # -- editing ------------------------------------------------------------
    def test_click_on_board_toggles_wall_and_clears_run(self):
        from src.visualization import controls as c
        from src.visualization.grid import GridRenderer
        self.click(c.ALGORITHM_BUTTONS[0][1])
        spot = GridRenderer(self.screen).cell_rect(7, 7).center
        before = self.app.maze.grid[7][7]
        self.app.handle_click(spot)
        self.assertNotEqual(self.app.maze.grid[7][7], before)
        self.assertEqual(self.app.animation.phase, "idle")
        self.assertIsNone(self.app.selected)

    def test_cannot_wall_start_or_goal_by_clicking(self):
        from src.visualization.grid import GridRenderer
        view = GridRenderer(self.screen)
        self.app.handle_click(view.cell_rect(*self.app.maze.start).center)
        self.app.handle_click(view.cell_rect(*self.app.maze.goal).center)
        self.assertFalse(self.app.maze.is_wall(*self.app.maze.start))
        self.assertFalse(self.app.maze.is_wall(*self.app.maze.goal))

    def test_click_outside_board_does_nothing(self):
        before = [r[:] for r in self.app.maze.grid]
        self.app.handle_click((590, 600))
        self.assertEqual(before, self.app.maze.grid)

    def test_generate_and_reset(self):
        from src.visualization import controls as c
        for _ in range(10):
            self.click(c.GENERATE_BUTTON)
            self.assertTrue(self.app.solvable)
            self.assertTrue(self.app.maze.is_solvable())
        self.click(c.RESET_BUTTON)
        self.assertTrue(all(v == 0 for r in self.app.maze.grid for v in r))
        self.assertIsNone(self.app.maze.weights)

    def test_terrain_toggle_changes_what_algorithms_receive(self):
        from src.visualization import controls as c
        self.click(c.GENERATE_BUTTON)
        self.click(c.TERRAIN_BUTTON)
        self.assertTrue(self.app.terrain_on)
        self.click(c.GENERATE_BUTTON)
        self.assertTrue(self.app.terrain_on)          # terrain follows the new maze
        self.click(c.ALGORITHM_BUTTONS[2][1])          # Dijkstra
        weights = self.app.maze.weights
        path = self.app.last_run["result"]["path"]
        self.assertEqual(self.app.last_run["cost"],
                         sum(weights[a][b] for a, b in path[1:]))
        self.click(c.TERRAIN_BUTTON)
        self.assertFalse(self.app.terrain_on)
        self.assertIsNone(self.app.last_run)
        self.app.draw()

    # -- controls -----------------------------------------------------------
    def test_pause_resume_and_speed(self):
        from src.visualization import controls as c
        self.click(c.PAUSE_BUTTON)                    # nothing running: ignored
        self.assertFalse(self.app.animation.paused)
        self.click(c.ALGORITHM_BUTTONS[0][1])
        self.click(c.PAUSE_BUTTON)
        self.assertTrue(self.app.animation.paused)
        frozen = self.app.animation.visited_shown
        self.app.update(5000)
        self.assertEqual(self.app.animation.visited_shown, frozen)
        self.click(c.PAUSE_BUTTON)
        self.assertFalse(self.app.animation.paused)
        before = self.app.animation.speed
        self.click(c.SPEED_PLUS)
        self.assertGreater(self.app.animation.speed, before)
        self.click(c.SPEED_MINUS)
        self.assertEqual(self.app.animation.speed, before)

    def test_clear_view(self):
        from src.visualization import controls as c
        self.click(c.ALGORITHM_BUTTONS[0][1])
        self.click(c.CLEAR_BUTTON)
        self.assertEqual(self.app.animation.phase, "idle")

    # -- compare ------------------------------------------------------------
    def test_compare_screen_and_save_charts(self):
        import config
        from src.visualization import controls as c
        with tempfile.TemporaryDirectory() as folder:
            old = config.RESULTS_DIR
            config.RESULTS_DIR = folder
            try:
                self.click(c.COMPARE_BUTTON)
                self.assertEqual(self.app.screen_name, "compare")
                self.assertEqual(len(self.app.compare_results), 5)
                self.app.draw()
                self.click(c.SAVE_CHARTS_BUTTON)
                if HAVE_MPL:
                    self.assertTrue(os.path.exists(
                        os.path.join(folder, "gui_comparison.png")))
                    self.assertTrue(os.path.exists(
                        os.path.join(folder, "gui_comparison.csv")))
                else:
                    self.assertIn("matplotlib", self.app.compare_message)
                self.click(c.COMPARE_BACK_BUTTON)
                self.assertEqual(self.app.screen_name, "game")
            finally:
                config.RESULTS_DIR = old

    def test_compare_refused_when_unsolvable(self):
        from src.visualization import controls as c
        for cell in ((0, 1), (1, 0)):
            self.app.maze.grid[cell[0]][cell[1]] = 1
        self.click(c.COMPARE_BUTTON)
        self.assertEqual(self.app.screen_name, "game")
        self.assertIn("No solution", self.app.status)

    def test_main_module_imports(self):
        import importlib
        self.assertTrue(callable(importlib.import_module("main").run))


if __name__ == "__main__":
    unittest.main()
