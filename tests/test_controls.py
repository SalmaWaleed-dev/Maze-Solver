import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.utils.constants import BASE_INTERVAL_MS, SPEEDS
from src.visualization.controls import AnimationController, validate_results


class ValidateResultsTests(unittest.TestCase):
    def test_accepts_good_and_normalises_to_tuples(self):
        out = validate_results({"visited": [[0, 1]], "path": [(0, 0), (0, 1)]}, 3, 3)
        self.assertEqual(out, {"visited": [(0, 1)], "path": [(0, 0), (0, 1)]})

    def test_rejects_bad_results(self):
        bad = [
            None, [], {"visited": []}, {"path": []},
            {"visited": "x", "path": []},
            {"visited": [(0,)], "path": []},
            {"visited": [(0, 1.0)], "path": []},
            {"visited": [(0, True)], "path": []},
            {"visited": [(3, 0)], "path": []},
            {"visited": [], "path": [(0, -1)]},
        ]
        for case in bad:
            with self.assertRaises(ValueError, msg=str(case)):
                validate_results(case, 3, 3)


class AnimationTests(unittest.TestCase):
    def cells(self, n):
        return [(0, i) for i in range(n)]

    def test_phases_in_order(self):
        a = AnimationController(speed_index=0)
        self.assertEqual(a.phase, "idle")
        a.load(self.cells(3), self.cells(2))
        self.assertEqual(a.phase, "visited")
        a.update(BASE_INTERVAL_MS * 3)
        self.assertEqual(a.visited_shown, 3)
        self.assertEqual(a.phase, "path")
        a.update(BASE_INTERVAL_MS * 2)
        self.assertEqual(a.phase, "done")
        self.assertTrue(a.finished)
        self.assertEqual(a.shown_path, self.cells(2))

    def test_big_step_crosses_phases_without_overshoot(self):
        a = AnimationController(speed_index=0)
        a.load(self.cells(2), self.cells(2))
        a.update(BASE_INTERVAL_MS * 100)
        self.assertEqual((a.visited_shown, a.path_shown), (2, 2))
        self.assertTrue(a.finished)

    def test_partial_time_accumulates(self):
        a = AnimationController(speed_index=0)
        a.load(self.cells(5), [])
        a.update(BASE_INTERVAL_MS * 0.6)
        self.assertEqual(a.visited_shown, 0)
        a.update(BASE_INTERVAL_MS * 0.6)
        self.assertEqual(a.visited_shown, 1)

    def test_pause_stops_progress(self):
        a = AnimationController(speed_index=0)
        a.load(self.cells(5), [])
        self.assertTrue(a.toggle_pause())
        a.update(10_000)
        self.assertEqual(a.visited_shown, 0)
        self.assertFalse(a.toggle_pause())
        a.update(BASE_INTERVAL_MS)
        self.assertEqual(a.visited_shown, 1)

    def test_cannot_pause_when_idle_or_done(self):
        a = AnimationController()
        self.assertFalse(a.toggle_pause())
        a.load([], [])
        self.assertTrue(a.finished)
        self.assertFalse(a.toggle_pause())

    def test_empty_visited_goes_straight_to_path_and_no_path_finishes(self):
        a = AnimationController()
        a.load([], self.cells(2))
        self.assertEqual(a.phase, "path")
        b = AnimationController()
        b.load(self.cells(2), [])
        b.update(10_000)
        self.assertTrue(b.finished)

    def test_speed_limits_and_effect(self):
        a = AnimationController(speed_index=0)
        a.change_speed(-5)
        self.assertEqual(a.speed, SPEEDS[0])
        a.change_speed(+99)
        self.assertEqual(a.speed, SPEEDS[-1])
        self.assertAlmostEqual(a.interval, BASE_INTERVAL_MS / SPEEDS[-1])
        a.load(self.cells(100), [])
        a.update(BASE_INTERVAL_MS)               # one slow-tick of time
        self.assertEqual(a.visited_shown, SPEEDS[-1])

    def test_clear_resets_everything(self):
        a = AnimationController()
        a.load(self.cells(3), self.cells(3))
        a.update(10_000)
        a.clear()
        self.assertEqual((a.phase, a.visited, a.path, a.paused), ("idle", [], [], False))


if __name__ == "__main__":
    unittest.main()
